# Setup

## Install
1. Use the public repository named exactly `M-Y-Samsam` (create it if needed). Back up any existing `README.md` first.
2. Copy everything from this package into its root, including the hidden `.github` folder. Commit and push to `main`.
3. **Settings → Actions → General → Workflow permissions**: choose *Read and write permissions*.
4. **Actions → Update profile dashboard → Run workflow**. It then runs daily.

## Token (optional)
The workflow uses the built-in `GITHUB_TOKEN`. If the run reports an API or permission error,
create a classic personal access token with only the `read:user` scope and save it as the
repository secret `METRICS_TOKEN` (**Settings → Secrets and variables → Actions**).
Never put a token in a file. Set an expiry date and renew it when it lapses.

## Manual edits (`profile.config.json`)
- `tagline`, `interests`
- `projects`: `repo` is the repository name only (empty links to your repository list), plus `title`, `description`, `tech`.

To show private contributions in the totals, enable *Private contributions* in your profile's
contribution settings. Private repository names are never drawn.

## Files
| File | Purpose |
|---|---|
| `README.md` | Profile page layout |
| `profile.config.json` | Your text and projects |
| `scripts/generate.py` | Fetches GitHub data and draws the SVGs |
| `.github/workflows/dashboard.yml` | Daily refresh and commit |
| `assets/` | Generated images (do not edit by hand) |

## Test locally
`GH_TOKEN=... python3 scripts/generate.py`, or add `--placeholder` to draw empty cards.

## Notes
- Data covers what GitHub's API reports. "Total commits" means commit contributions GitHub counts for your account.
- Tech stack icons load from skillicons.dev, the only third-party image service.
- GitHub can pause scheduled workflows in inactive repositories; re-enable them in the Actions tab.
