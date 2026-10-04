$ErrorActionPreference = "Continue"
function Add-Skills($repo, $skills) { npx -y skills add $repo -g -a codex -y -s @skills }

# Go (Boot.dev backend track)
Add-Skills samber/cc-skills-golang @(
  "golang-how-to","golang-code-style","golang-naming","golang-error-handling","golang-testing",
  "golang-concurrency","golang-context","golang-project-layout","golang-design-patterns",
  "golang-database","golang-security","golang-performance","golang-troubleshooting")

# C, Python, testing, security review (Trail of Bits)
Add-Skills trailofbits/skills @(
  "c-review","address-sanitizer","modern-python","property-based-testing","sharp-edges",
  "differential-review","second-opinion","supply-chain-risk-auditor")

# Frontend design taste (viral on skills.sh)
Add-Skills leonxlnx/taste-skill @(
  "design-taste-frontend","redesign-existing-projects","high-end-visual-design","minimalist-ui")

# Postgres
Add-Skills supabase/agent-skills @("supabase-postgres-best-practices")

# Back up to GitHub
Set-Location $HOME\.agents
git add .
git commit -m "Add Go, C/Python, security, design and Postgres skills"
git push
Write-Host "`nTotal skills:" (Get-ChildItem $HOME\.agents\skills -Directory).Count
