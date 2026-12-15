package main

// The bindings under gen/ are committed: `go run <module>@<version>` builds from the module zip and cannot run go generate.
//go:generate -command buf go run github.com/bufbuild/buf/cmd/buf@v1.76.0
//go:generate buf lint
//go:generate buf generate
