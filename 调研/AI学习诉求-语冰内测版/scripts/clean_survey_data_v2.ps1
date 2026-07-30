$ErrorActionPreference = 'Stop'

$csvFiles = @(Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot '..') -Filter '*.csv' | Sort-Object Name)
if ($csvFiles.Count -eq 0) {
  throw 'No CSV source file found in the project root.'
}

$inputPath = $csvFiles[0].FullName
$outputDir = Join-Path $PSScriptRoot '..\cleaned_data'
New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

$rows = Import-Csv -LiteralPath $inputPath
if ($rows.Count -eq 0) {
  throw 'Source CSV has no data rows.'
}

$headers = @($rows[0].PSObject.Properties.Name)
function Q([int]$index) {
  return $script:headers[$index]
}

$singleFields = @(
  @{ field = 'respondent_id'; index = 0; type = 'id'; note = 'Retained anonymous respondent identifier from source.' },
  @{ field = 'grade'; index = 1; type = 'single_choice'; note = '' },
  @{ field = 'major_category'; index = 2; type = 'single_choice'; note = '' },
  @{ field = 'plan_next_1_2_years'; index = 3; type = 'single_choice'; note = '' },
  @{ field = 'ai_stage'; index = 4; type = 'single_choice'; note = '' },
  @{ field = 'core_driver'; index = 7; type = 'single_choice'; note = '' },
  @{ field = 'preferred_learning_format'; index = 9; type = 'single_choice'; note = '' },
  @{ field = 'course_frequency'; index = 15; type = 'single_choice'; note = '' }
)

$multiFields = @(
  @{ id = 'learning_channels'; index = 5; limit = $null },
  @{ id = 'pain_points'; index = 6; limit = $null },
  @{ id = 'focus_directions'; index = 8; limit = 2 },
  @{ id = 'support_resources'; index = 10; limit = $null },
  @{ id = 'ai_use_cases'; index = 12; limit = $null },
  @{ id = 'course_outcomes'; index = 13; limit = $null },
  @{ id = 'activity_forms'; index = 14; limit = $null }
)

$openFields = @(
  @{ id = 'campus_activity_suggestions'; index = 11 }
)

function Normalize-Option([string]$value) {
  if ($null -eq $value) { return '' }
  $normalized = $value.Trim()
  $normalized = $normalized -replace '\s+', ' '
  $normalized = $normalized -replace ':\s+', ':'
  $normalized = $normalized -replace '^"|"$', ''
  return $normalized.Trim()
}

function Split-Multi([string]$value) {
  if ([string]::IsNullOrWhiteSpace($value)) { return @() }
  return @($value -split ',' | ForEach-Object { Normalize-Option $_ } | Where-Object { $_ -ne '' })
}

function Get-QuestionPrefix([string]$questionId) {
  switch ($questionId) {
    'learning_channels' { return 'LC' }
    'pain_points' { return 'PP' }
    'focus_directions' { return 'FD' }
    'support_resources' { return 'SR' }
    'ai_use_cases' { return 'UC' }
    'course_outcomes' { return 'CO' }
    'activity_forms' { return 'AF' }
    default { return 'OP' }
  }
}

$optionCodeMap = @{}
function Get-OptionCode([string]$questionId, [string]$optionText) {
  $key = "$questionId|$optionText"
  if (-not $script:optionCodeMap.ContainsKey($key)) {
    $prefix = Get-QuestionPrefix $questionId
    $existingCount = ($script:optionCodeMap.Keys | Where-Object { $_.StartsWith("$questionId|") }).Count
    $script:optionCodeMap[$key] = ('{0}_{1:00}' -f $prefix, ($existingCount + 1))
  }
  return $script:optionCodeMap[$key]
}

$singleOut = foreach ($row in $rows) {
  [PSCustomObject]@{
    respondent_id = $row.(Q 0)
    grade = $row.(Q 1)
    major_category = $row.(Q 2)
    plan_next_1_2_years = $row.(Q 3)
    ai_stage = $row.(Q 4)
    core_driver = $row.(Q 7)
    preferred_learning_format = $row.(Q 9)
    course_frequency = $row.(Q 15)
  }
}

$multiOut = New-Object System.Collections.Generic.List[object]
$qualityOut = New-Object System.Collections.Generic.List[object]

foreach ($row in $rows) {
  foreach ($field in $multiFields) {
    $questionText = Q $field.index
    $options = @(Split-Multi $row.$questionText)
    if ($null -ne $field.limit -and $options.Count -gt $field.limit) {
      $qualityOut.Add([PSCustomObject]@{
        check_type = 'multi_select_limit_violation'
        respondent_id = $row.(Q 0)
        question_id = $field.id
        detail = "Selected $($options.Count) options; limit is $($field.limit)."
        value = ($options -join ' | ')
      })
    }

    foreach ($option in $options) {
      $multiOut.Add([PSCustomObject]@{
        respondent_id = $row.(Q 0)
        question_id = $field.id
        question_text = $questionText
        option_code = Get-OptionCode $field.id $option
        option_standard = $option
      })
    }
  }
}

$openOut = foreach ($row in $rows) {
  foreach ($field in $openFields) {
    $questionText = Q $field.index
    $response = if ($null -eq $row.$questionText) { '' } else { $row.$questionText.Trim() }
    $isNoSuggestion = ($response -eq 'no' -or $response -eq 'none' -or $response.Length -le 1)
    [PSCustomObject]@{
      respondent_id = $row.(Q 0)
      question_id = $field.id
      question_text = $questionText
      response_text = $response
      is_no_suggestion = $isNoSuggestion
    }
  }
}

$fieldDict = New-Object System.Collections.Generic.List[object]
foreach ($field in $singleFields) {
  $fieldDict.Add([PSCustomObject]@{
    question_id = $field.field
    output_field = $field.field
    original_question = Q $field.index
    field_type = $field.type
    output_file = '01_single_choice_anonymized.csv'
    note = $field.note
  })
}
foreach ($field in $multiFields) {
  $fieldDict.Add([PSCustomObject]@{
    question_id = $field.id
    output_field = 'option_code; option_standard'
    original_question = Q $field.index
    field_type = 'multi_choice_long'
    output_file = '02_multi_choice_long.csv'
    note = if ($null -ne $field.limit) { "Selection limit: $($field.limit)." } else { '' }
  })
}
foreach ($field in $openFields) {
  $fieldDict.Add([PSCustomObject]@{
    question_id = $field.id
    output_field = 'response_text; is_no_suggestion'
    original_question = Q $field.index
    field_type = 'open_text_long'
    output_file = '03_open_text_long.csv'
    note = 'Name is excluded from all outputs.'
  })
}
$fieldDict.Add([PSCustomObject]@{
  question_id = 'name'
  output_field = ''
  original_question = Q 16
  field_type = 'personally_identifiable_information'
  output_file = 'excluded'
  note = 'Removed for anonymization.'
})

$optionDict = $multiOut |
  Group-Object question_id, option_code, option_standard |
  ForEach-Object {
    $first = $_.Group[0]
    [PSCustomObject]@{
      question_id = $first.question_id
      option_code = $first.option_code
      option_standard = $first.option_standard
      selection_count = $_.Count
    }
  } |
  Sort-Object question_id, option_code

$missingCount = 0
foreach ($row in $rows) {
  foreach ($header in $headers) {
    if ([string]::IsNullOrWhiteSpace($row.$header)) { $missingCount++ }
  }
}

$qualityOut.Add([PSCustomObject]@{
  check_type = 'source_summary'
  respondent_id = ''
  question_id = ''
  detail = "Source rows: $($rows.Count); source columns: $($headers.Count); missing values: $missingCount."
  value = ''
})
$qualityOut.Add([PSCustomObject]@{
  check_type = 'anonymization'
  respondent_id = ''
  question_id = 'name'
  detail = 'The name field was excluded from cleaned outputs.'
  value = Q 16
})

$singleOut | Export-Csv -LiteralPath (Join-Path $outputDir '01_single_choice_anonymized.csv') -NoTypeInformation -Encoding UTF8
$multiOut | Export-Csv -LiteralPath (Join-Path $outputDir '02_multi_choice_long.csv') -NoTypeInformation -Encoding UTF8
$openOut | Export-Csv -LiteralPath (Join-Path $outputDir '03_open_text_long.csv') -NoTypeInformation -Encoding UTF8
$fieldDict | Export-Csv -LiteralPath (Join-Path $outputDir '00_field_dictionary.csv') -NoTypeInformation -Encoding UTF8
$optionDict | Export-Csv -LiteralPath (Join-Path $outputDir '04_option_dictionary.csv') -NoTypeInformation -Encoding UTF8
$qualityOut | Export-Csv -LiteralPath (Join-Path $outputDir '05_data_quality_checks.csv') -NoTypeInformation -Encoding UTF8

Write-Output "input=$inputPath"
Write-Output "output_dir=$outputDir"
Write-Output "single_rows=$($singleOut.Count)"
Write-Output "multi_rows=$($multiOut.Count)"
Write-Output "open_rows=$($openOut.Count)"
Write-Output "option_rows=$($optionDict.Count)"
Write-Output "quality_rows=$($qualityOut.Count)"
