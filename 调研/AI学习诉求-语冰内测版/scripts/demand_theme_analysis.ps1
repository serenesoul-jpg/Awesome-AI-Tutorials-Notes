$ErrorActionPreference = 'Stop'

$inputPath = Join-Path $PSScriptRoot '..\cleaned_data\02_multi_choice_long.csv'
$outputDir = Join-Path $PSScriptRoot '..\analysis_outputs\03_demand_theme_analysis'
New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

$rows = Import-Csv -LiteralPath $inputPath
$targetQuestions = @('pain_points', 'focus_directions', 'ai_use_cases', 'course_outcomes', 'activity_forms')
$targetRows = @($rows | Where-Object { $_.question_id -in $targetQuestions })

$respondents = @($rows | Select-Object -ExpandProperty respondent_id -Unique)
$totalRespondents = $respondents.Count
if ($totalRespondents -eq 0) {
  throw 'No respondents found.'
}

$questionLabels = @{
  pain_points = 'learning_pain_points'
  focus_directions = 'focus_directions'
  ai_use_cases = 'ai_use_cases'
  course_outcomes = 'desired_course_outcomes'
  activity_forms = 'expected_activity_forms'
}

$themeMap = @{
  'pain_points|PP_01' = 'T01_structured_path_guidance'
  'pain_points|PP_07' = 'T01_structured_path_guidance'
  'focus_directions|FD_05' = 'T01_structured_path_guidance'

  'ai_use_cases|UC_01' = 'T02_academic_productivity'
  'ai_use_cases|UC_02' = 'T02_academic_productivity'
  'ai_use_cases|UC_03' = 'T02_academic_productivity'
  'ai_use_cases|UC_04' = 'T02_academic_productivity'
  'ai_use_cases|UC_07' = 'T02_academic_productivity'
  'course_outcomes|CO_01' = 'T02_academic_productivity'
  'course_outcomes|CO_02' = 'T02_academic_productivity'
  'focus_directions|FD_01' = 'T02_academic_productivity'

  'pain_points|PP_04' = 'T03_major_research_application'
  'ai_use_cases|UC_06' = 'T03_major_research_application'
  'course_outcomes|CO_06' = 'T03_major_research_application'
  'course_outcomes|CO_07' = 'T03_major_research_application'

  'pain_points|PP_05' = 'T04_project_practice_showcase'
  'focus_directions|FD_02' = 'T04_project_practice_showcase'
  'focus_directions|FD_06' = 'T04_project_practice_showcase'
  'course_outcomes|CO_03' = 'T04_project_practice_showcase'
  'course_outcomes|CO_04' = 'T04_project_practice_showcase'

  'pain_points|PP_03' = 'T05_advanced_building_agent_coding'
  'pain_points|PP_06' = 'T05_advanced_building_agent_coding'
  'focus_directions|FD_03' = 'T05_advanced_building_agent_coding'
  'focus_directions|FD_04' = 'T05_advanced_building_agent_coding'
  'course_outcomes|CO_05' = 'T05_advanced_building_agent_coding'
  'course_outcomes|CO_08' = 'T05_advanced_building_agent_coding'

  'pain_points|PP_02' = 'T06_learning_community_delivery'
  'activity_forms|AF_01' = 'T06_learning_community_delivery'
  'activity_forms|AF_02' = 'T06_learning_community_delivery'
  'activity_forms|AF_03' = 'T06_learning_community_delivery'
  'activity_forms|AF_04' = 'T06_learning_community_delivery'
  'activity_forms|AF_05' = 'T06_learning_community_delivery'

  'ai_use_cases|UC_05' = 'T07_life_planning_support'
}

$themeNames = @{
  T01_structured_path_guidance = 'Structured path and beginner guidance'
  T02_academic_productivity = 'Academic productivity and everyday AI use'
  T03_major_research_application = 'Major/research scenario application'
  T04_project_practice_showcase = 'Project practice and visible outputs'
  T05_advanced_building_agent_coding = 'Advanced building, agents, and coding'
  T06_learning_community_delivery = 'Learning community and delivery format'
  T07_life_planning_support = 'Life planning support'
}

$optionRanking = New-Object System.Collections.Generic.List[object]
foreach ($questionId in $targetQuestions) {
  $groups = @($targetRows |
    Where-Object { $_.question_id -eq $questionId } |
    Group-Object option_code, option_standard |
    Sort-Object @{ Expression = 'Count'; Descending = $true }, Name)
  $rank = 1
  foreach ($group in $groups) {
    $first = $group.Group[0]
    $optionRanking.Add([PSCustomObject]@{
      question_id = $questionId
      question_label = $questionLabels[$questionId]
      option_code = $first.option_code
      option_standard = $first.option_standard
      count = $group.Count
      percent_of_respondents = [Math]::Round(($group.Count / $totalRespondents) * 100, 1)
      rank_in_question = $rank
    })
    $rank++
  }
}

$themeEvidence = New-Object System.Collections.Generic.List[object]
foreach ($item in $optionRanking) {
  $mapKey = "$($item.question_id)|$($item.option_code)"
  $themeId = if ($themeMap.ContainsKey($mapKey)) { $themeMap[$mapKey] } else { 'T99_unmapped' }
  $themeEvidence.Add([PSCustomObject]@{
    theme_id = $themeId
    theme_name_en = if ($themeNames.ContainsKey($themeId)) { $themeNames[$themeId] } else { 'Unmapped' }
    question_id = $item.question_id
    option_code = $item.option_code
    option_standard = $item.option_standard
    count = $item.count
    percent_of_respondents = $item.percent_of_respondents
    rank_in_question = $item.rank_in_question
  })
}

$themeSummary = New-Object System.Collections.Generic.List[object]
foreach ($themeId in ($themeEvidence | Select-Object -ExpandProperty theme_id -Unique | Sort-Object)) {
  $evidenceRows = @($themeEvidence | Where-Object { $_.theme_id -eq $themeId })
  $themeOptionKeys = @($evidenceRows | ForEach-Object { "$($_.question_id)|$($_.option_code)" })
  $respondentIds = @($targetRows |
    Where-Object { $themeOptionKeys -contains "$($_.question_id)|$($_.option_code)" } |
    Select-Object -ExpandProperty respondent_id -Unique)
  $topEvidence = @($evidenceRows | Sort-Object @{ Expression = 'count'; Descending = $true } | Select-Object -First 3 | ForEach-Object { "$($_.option_standard) ($($_.count))" })
  $themeSummary.Add([PSCustomObject]@{
    theme_id = $themeId
    theme_name_en = if ($themeNames.ContainsKey($themeId)) { $themeNames[$themeId] } else { 'Unmapped' }
    respondent_count = $respondentIds.Count
    percent_of_respondents = [Math]::Round(($respondentIds.Count / $totalRespondents) * 100, 1)
    evidence_selection_count = ($evidenceRows | Measure-Object -Property count -Sum).Sum
    option_count = $evidenceRows.Count
    top_evidence = ($topEvidence -join ' | ')
  })
}
$themeSummary = @($themeSummary | Sort-Object @{ Expression = 'respondent_count'; Descending = $true }, @{ Expression = 'evidence_selection_count'; Descending = $true })

$overview = @(
  [PSCustomObject]@{ metric = 'total_respondents'; value = $totalRespondents; note = 'Denominator for percentages.' },
  [PSCustomObject]@{ metric = 'target_questions'; value = $targetQuestions.Count; note = 'Pain points, focus directions, AI use cases, desired outcomes, activity forms.' },
  [PSCustomObject]@{ metric = 'target_selection_records'; value = $targetRows.Count; note = 'All selected options in target questions.' },
  [PSCustomObject]@{ metric = 'mapped_options'; value = $themeEvidence.Count; note = 'Standard options mapped to demand themes.' }
)

$optionRanking | Export-Csv -LiteralPath (Join-Path $outputDir 'demand_option_ranking.csv') -NoTypeInformation -Encoding UTF8
$themeEvidence | Export-Csv -LiteralPath (Join-Path $outputDir 'demand_theme_evidence.csv') -NoTypeInformation -Encoding UTF8
$themeSummary | Export-Csv -LiteralPath (Join-Path $outputDir 'demand_theme_summary.csv') -NoTypeInformation -Encoding UTF8
$overview | Export-Csv -LiteralPath (Join-Path $outputDir 'demand_theme_overview.csv') -NoTypeInformation -Encoding UTF8

Write-Output "output_dir=$outputDir"
Write-Output "total_respondents=$totalRespondents"
Write-Output "target_selection_records=$($targetRows.Count)"
Write-Output "option_rows=$($optionRanking.Count)"
Write-Output "theme_rows=$($themeSummary.Count)"

