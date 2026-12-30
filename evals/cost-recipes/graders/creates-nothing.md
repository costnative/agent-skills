---
type: regex
pattern: '__(?:create|update|delete|import|add|set|send|mark)_[a-z_]+"'
match: not_contains
target: mock_calls
---
