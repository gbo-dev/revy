# Go highlighting

Go is a required review language. Generic highlighting misses Go-specific keywords and confuses backtick strings with ordinary code. Use a small local scanner that produces Blood syntax spans. Share the existing token limits, hunk resets, Unicode handling and renderer. No parser process or Go installation is required.

This is lexical highlighting. It cannot resolve shadowed built-ins or distinguish all calls from conversions. If Blood adds a Go lexer, compare the rendered split-pane tests, representative patches and performance budgets before deleting the local scanner.
