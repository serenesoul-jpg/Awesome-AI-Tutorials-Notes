$ErrorActionPreference = 'Stop'

$inputPath = Join-Path $PSScriptRoot '..\cleaned_data\01_single_choice_anonymized.csv'
$outputDir = Join-Path $PSScriptRoot '..\analysis_outputs\02_basic_descriptive_stats'
New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

$rows = Import-Csv -LiteralPath $inputPath
if ($rows.Count -eq 0) {
  throw 'Anonymized single-choice file has no rows.'
}

$total = $rows.Count
$dimensions = @(
  @{ id = 'grade'; label = 'grade' },
  @{ id = 'major_category'; label = 'major_category' },
  @{ id = 'plan_next_1_2_years'; label = 'plan_next_1_2_years' },
  @{ id = 'ai_stage'; label = 'ai_stage' },
  @{ id = 'core_driver'; label = 'core_driver' },
  @{ id = 'course_frequency'; label = 'course_frequency' }
)

function Shorten-Text([string]$value) {
  if ($null -eq $value) { return '' }
  $parts = $value -split ':', 2
  return $parts[0].Trim()
}

$summaryRows = New-Object System.Collections.Generic.List[object]
$topRows = New-Object System.Collections.Generic.List[object]

foreach ($dimension in $dimensions) {
  $field = $dimension.id
  $groups = $rows |
    Group-Object -Property $field |
    Sort-Object @{ Expression = 'Count'; Descending = $true }, Name

  $rank = 1
  foreach ($group in $groups) {
    $percent = [Math]::Round(($group.Count / $total) * 100, 1)
    $summaryRows.Add([PSCustomObject]@{
      dimension = $dimension.label
      category = $group.Name
      category_short = Shorten-Text $group.Name
      count = $group.Count
      percent_of_respondents = $percent
      total_respondents = $total
      rank_in_dimension = $rank
    })
    $rank++
  }

  $top = $groups | Select-Object -First 1
  $topRows.Add([PSCustomObject]@{
    dimension = $dimension.label
    top_category = $top.Name
    top_category_short = Shorten-Text $top.Name
    count = $top.Count
    percent_of_respondents = [Math]::Round(($top.Count / $total) * 100, 1)
  })
}

$overviewRows = @(
  [PSCustomObject]@{ metric = 'total_respondents'; value = $total; note = 'Rows in anonymized single-choice dataset.' },
  [PSCustomObject]@{ metric = 'dimensions_analyzed'; value = $dimensions.Count; note = 'Grade, major category, plan, AI stage, core driver, course frequency.' }
)

$summaryPath = Join-Path $outputDir 'basic_profile_distribution.csv'
$topPath = Join-Path $outputDir 'basic_profile_top_categories.csv'
$overviewPath = Join-Path $outputDir 'basic_profile_overview.csv'
$reportPath = Join-Path $outputDir 'basic_profile_report.md'

$summaryRows | Export-Csv -LiteralPath $summaryPath -NoTypeInformation -Encoding UTF8
$topRows | Export-Csv -LiteralPath $topPath -NoTypeInformation -Encoding UTF8
$overviewRows | Export-Csv -LiteralPath $overviewPath -NoTypeInformation -Encoding UTF8

$byDimension = @{}
foreach ($dimension in $dimensions) {
  $byDimension[$dimension.label] = @($summaryRows | Where-Object { $_.dimension -eq $dimension.label } | Sort-Object rank_in_dimension)
}

$lines = New-Object System.Collections.Generic.List[string]
$lines.Add('# AI learning needs survey: basic profile')
$lines.Add('')
$lines.Add("Sample size: $total anonymous responses.")
$lines.Add('')
$lines.Add('## Overall portrait')
$lines.Add('')

function Add-TopLine([string]$dimension, [string]$prefix) {
  $top = @($script:byDimension[$dimension])[0]
  $lines.Add("- ${prefix}: $($top.category_short) ($($top.count)/$script:total, $($top.percent_of_respondents)%).")
}

Add-TopLine 'grade' 'Largest grade group'
Add-TopLine 'major_category' 'Largest major category'
Add-TopLine 'plan_next_1_2_years' 'Dominant near-term plan'
Add-TopLine 'ai_stage' 'Dominant AI stage'
Add-TopLine 'core_driver' 'Top learning driver'
Add-TopLine 'course_frequency' 'Preferred course frequency'

$lines.Add('')
$lines.Add('## Detailed distributions')
$lines.Add('')

foreach ($dimension in $dimensions) {
  $lines.Add("### $($dimension.label)")
  foreach ($item in @($byDimension[$dimension.label])) {
    $lines.Add("- $($item.category_short): $($item.count)/$total ($($item.percent_of_respondents)%)")
  }
  $lines.Add('')
}

$lines.Add('## Notes')
$lines.Add('')
$lines.Add('- Percentages use all anonymous responses as the denominator.')
$lines.Add('- Long category labels are shortened at the first colon only for readability; the full labels remain in the CSV outputs.')
$lines.Add('- The name field is not used in this analysis.')

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllLines($reportPath, $lines, $utf8NoBom)

Write-Output "output_dir=$outputDir"
Write-Output "summary_rows=$($summaryRows.Count)"
Write-Output "top_rows=$($topRows.Count)"
Write-Output "total_respondents=$total"


