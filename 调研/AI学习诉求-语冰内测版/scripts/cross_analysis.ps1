# cross_analysis.ps1 - Cross-tabulation of demand options by major/grade/AI stage
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $here

$singleFile = Join-Path $root "cleaned_data\01_single_choice_anonymized.csv"
$multiFile  = Join-Path $root "cleaned_data\02_multi_choice_long.csv"
$optFile    = Join-Path $root "cleaned_data\04_option_dictionary.csv"
$outDir     = Join-Path $root "analysis_outputs\04_cross_analysis"
if (!(Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir | Out-Null }

$single = Import-Csv -LiteralPath $singleFile
$multi  = Import-Csv -LiteralPath $multiFile
$opts   = Import-Csv -LiteralPath $optFile

$total = $single.Count

# Build respondent lookup: id -> grade, major_category, ai_stage
$lookup = @{}
foreach ($r in $single) {
  $lookup[$r.respondent_id] = $r
}

# Grouping variables
$groupFields = @("grade","major_category","ai_stage")

# Target question_ids for cross analysis
$targetQids = @("pain_points","focus_directions","ai_use_cases","course_outcomes","activity_forms")

# Build option label lookup
$optLabel = @{}
foreach ($o in $opts) {
  $key = "$($o.question_id)|$($o.option_code)"
  $optLabel[$key] = $o.option_standard
}

# For each grouping variable, for each target question, compute per-group selection rates
$allRows = @()
$highlightRows = @()

foreach ($gf in $groupFields) {
  # Get groups
  $groups = $single | Group-Object -Property $gf
  foreach ($grp in $groups) {
    $gName = $grp.Name
    $gIds = @($grp.Group | ForEach-Object { $_.respondent_id })
    $gN = $gIds.Count
    if ($gN -lt 2) { continue }  # skip tiny groups

    foreach ($qid in $targetQids) {
      # Get options for this question
      $qOpts = $opts | Where-Object { $_.question_id -eq $qid } | Sort-Object option_code
      foreach ($qo in $qOpts) {
        $oc = $qo.option_code
        $label = $qo.option_standard
        # Count selections in this group
        $sel = ($multi | Where-Object { $_.respondent_id -in $gIds -and $_.question_id -eq $qid -and $_.option_code -eq $oc }).Count
        $pct = [math]::Round($sel / $gN * 100, 1)
        # Overall rate
        $overallSel = ($multi | Where-Object { $_.question_id -eq $qid -and $_.option_code -eq $oc }).Count
        $overallPct = [math]::Round($overallSel / $total * 100, 1)
        $diff = [math]::Round($pct - $overallPct, 1)

        $row = [PSCustomObject]@{
          group_field     = $gf
          group_value     = $gName
          group_n         = $gN
          question_id     = $qid
          option_code     = $oc
          option_standard = $label
          group_count     = $sel
          group_pct       = $pct
          overall_count   = $overallSel
          overall_pct     = $overallPct
          diff_pct        = $diff
        }
        $allRows += $row

        # Highlight: |diff| >= 15pp and group_n >= 5
        if ([math]::Abs($diff) -ge 15 -and $gN -ge 5) {
          $highlightRows += $row
        }
      }
    }
  }
}

# Save full cross table
$crossFile = Join-Path $outDir "cross_analysis_full.csv"
$allRows | Export-Csv -LiteralPath $crossFile -NoTypeInformation -Encoding UTF8

# Save highlights
$hlFile = Join-Path $outDir "cross_analysis_highlights.csv"
$highlightRows | Export-Csv -LiteralPath $hlFile -NoTypeInformation -Encoding UTF8

# Summary stats
$summaryFile = Join-Path $outDir "cross_analysis_summary.csv"
$summaryRows = @()
foreach ($gf in $groupFields) {
  $groups = $single | Group-Object -Property $gf
  foreach ($grp in $groups) {
    $gN = $grp.Count
    $nHighlights = ($highlightRows | Where-Object { $_.group_field -eq $gf -and $_.group_value -eq $grp.Name }).Count
    $summaryRows += [PSCustomObject]@{
      group_field       = $gf
      group_value       = $grp.Name
      group_n           = $gN
      highlight_count   = $nHighlights
    }
  }
}
$summaryRows | Export-Csv -LiteralPath $summaryFile -NoTypeInformation -Encoding UTF8

Write-Output "output_dir=$outDir"
Write-Output "total_respondents=$total"
Write-Output "cross_rows=$($allRows.Count)"
Write-Output "highlight_rows=$($highlightRows.Count)"
