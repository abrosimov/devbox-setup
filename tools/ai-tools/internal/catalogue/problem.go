package catalogue

import (
	"cmp"
	"slices"
)

type Problem struct {
	Path    string
	Message string
}

func (p Problem) String() string {
	return p.Path + ": " + p.Message
}

type problemSet struct {
	seen map[Problem]struct{}
}

func (s *problemSet) add(path, message string) {
	if s.seen == nil {
		s.seen = make(map[Problem]struct{})
	}
	s.seen[Problem{Path: path, Message: message}] = struct{}{}
}

func (s *problemSet) sorted() []Problem {
	out := make([]Problem, 0, len(s.seen))
	for p := range s.seen {
		out = append(out, p)
	}
	slices.SortFunc(out, func(a, b Problem) int {
		return cmp.Or(cmp.Compare(a.Path, b.Path), cmp.Compare(a.Message, b.Message))
	})
	return out
}
