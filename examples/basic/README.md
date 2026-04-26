# Basic Example

## Capture and compare

```bash
# Step 1: capture baseline
envsnap capture --output baseline.yml

# Step 2: make some changes to your environment
pip install requests

# Step 3: capture again
envsnap capture --output updated.yml

# Step 4: diff
envsnap diff baseline.yml updated.yml
```

Expected output:

```yaml
old_timestamp: "2026-04-18T10:00:00+00:00"
new_timestamp: "2026-04-18T10:05:00+00:00"
package_changes:
  - name: "requests"
    status: "added"
    new_version: "2.31.0"
summary:
  runtimes_added: 0
  runtimes_removed: 0
  runtimes_changed: 0
  packages_added: 1
  packages_removed: 0
  packages_changed: 0
```
