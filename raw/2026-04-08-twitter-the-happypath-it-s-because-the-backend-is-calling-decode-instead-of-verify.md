---
source: bookmarkbrain
platform: twitter
original_url: https://x.com/The_HappyPath/status/2036411281436000503
author: The_HappyPath
saved_at: 2026-04-08T07:53:07.963Z
tags: [coding]
signal_score: 6
key_insight: ""
action: read_later
compiled: true
compiled_at: 2026-04-09T13:17:38.117528+00:00
---

# It’s because the backend is calling decode() instead of verify().

decode() read

It’s because the backend is calling decode() instead of verify().

decode() reads the payload without checking the signature. verify() validates it against the secret key.

Skip that step, and anyone can edit the payload to whatever they want.

## AI Analysis
Signal Score: 6/10
Recommended Action: read_later
