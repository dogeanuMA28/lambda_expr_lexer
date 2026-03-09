from dataclasses import dataclass
from typing import List
from collections import deque
from .NFA import NFA

EPSILON = ''

class Regex:
	def thompson(self) -> NFA[int]:
		pass

@dataclass
class Token:
	pass

@dataclass
class KleenStar(Token):
	pass

@dataclass
class Union(Token):
	pass

@dataclass
class Plus(Token):
	pass

@dataclass
class QuestionMark(Token):
	pass

@dataclass
class StartParenthesis(Token):
	pass

@dataclass
class CloseParenthesis(Token):
	pass

@dataclass
class CapitalLetters(Token):
	pass

@dataclass
class LowerCaseLetters(Token):
	pass

@dataclass
class Digits(Token):
	pass

@dataclass
class Eps(Token):
	pass

@dataclass
class Char(Token):
	value: str

@dataclass
class RegexParser:
	tokens: deque

	def __init__(self, regex: str):
		self.tokens = deque()
		i = 0
		n = len(regex)

		while i < n:
			c = regex[i]
			i += 1

			# if whitespace with no \\ skip
			if c == ' ':
				continue

			if c == '*':
				self.tokens.append(KleenStar())
			elif c == '|':
				self.tokens.append(Union())
			elif c == '+':
				self.tokens.append(Plus())
			elif c == '?':
				self.tokens.append(QuestionMark())
			elif c == '(':
				self.tokens.append(StartParenthesis())
			elif c == ')':
				self.tokens.append(CloseParenthesis())
			elif c == '[':
				if self.match_literal("A-Z]", i, regex):
					self.tokens.append(CapitalLetters())
					i += len("A-Z]")
				elif self.match_literal("a-z]", i, regex):
					self.tokens.append(LowerCaseLetters())
					i += len("a-z]")
				elif self.match_literal("0-9]", i, regex):
					self.tokens.append(Digits())
					i += len("0-9]")
			elif c == '\\':
				self.tokens.append(Char(regex[i]))
				i += 1
			elif c == 'e' and regex.startswith("ps", i):
				self.tokens.append(Eps())
				i += 2
			else:
				self.tokens.append(Char(c))

	def match_literal(self, s: str, i: int, regex: str) -> bool:
		if regex.startswith(s, i):
			return True
		return False
	
	def take_next_tok(self) -> Token:
		next = None
		if self.tokens:
			next = self.tokens.popleft()
		return next
	
	def look_ahead(self) -> Token:
		next = None
		if self.tokens:
			next = self.tokens[0]
		return next

@dataclass
class CharNFA(Regex):
	value: str

	def thompson(self) -> NFA[int]:
		S = {self.value}
		K = {0, 1}
		q0 = 0
		d = {(0, self.value): {1}}
		F = {1}
		return NFA(S, K, q0, d, F)


@dataclass
class EpsilonNFA(Regex):
	def thompson(self) -> NFA[int]:
		S = set()
		K = {0, 1}
		q0 = 0
		d = {(0, EPSILON): {1}}
		F = {1}
		return NFA(S, K, q0, d, F)

@dataclass
class ConcatNFA(Regex):
	left: Regex
	right: Regex

	def thompson(self) -> NFA[int]:
		nfa_left = self.left.thompson()
		offset = max(nfa_left.K)
		nfa_right = self.right.thompson().remap_states(lambda s: s + offset + 1)

		q0 = nfa_left.q0

		qf = nfa_right.F

		d = nfa_left.d | nfa_right.d

		for f in nfa_left.F:
			d[(f, EPSILON)] = {nfa_right.q0}

		S = nfa_left.S | nfa_right.S
		K = nfa_left.K | nfa_right.K

		return NFA(S, K, q0, d, qf)

@dataclass
class UnionNFA(Regex):
	left: Regex
	right: Regex

	def thompson(self) -> NFA[int]:
		nfa_left = self.left.thompson().remap_states(lambda s: s + 1)
		offset = max(nfa_left.K)
		nfa_right = self.right.thompson().remap_states(lambda s: s + offset + 1)
		
		q0 = 0
		qf = max(nfa_right.K) + 1

		d = nfa_left.d | nfa_right.d
		d[(q0, EPSILON)] = {nfa_left.q0, nfa_right.q0}

		for f in nfa_left.F:
			d[(f, EPSILON)] = {qf}

		for f in nfa_right.F:
			d[(f, EPSILON)] = {qf}

		S = nfa_left.S | nfa_right.S
		K = {q0, qf} | nfa_left.K | nfa_right.K

		return NFA(S, K, q0, d, {qf})

@dataclass
class KleenStarNFA(Regex):
	expr: Regex

	def thompson(self):
		nfa = self.expr.thompson().remap_states(lambda s: s + 1)

		q0 = 0
		qf = max(nfa.K) + 1
		d = nfa.d

		d[(q0, EPSILON)] = {nfa.q0, qf}

		for f in nfa.F:
			d.setdefault((f, EPSILON), set()).update({nfa.q0, qf})

		S = nfa.S
		K = nfa.K | {q0, qf}
		F = {qf}

		return NFA(S, K, q0, d, F)


@dataclass
class PlusNFA(Regex):
	expr: Regex

	def thompson(self) -> NFA[int]:
		nfa = self.expr.thompson().remap_states(lambda s: s + 1)
		q0 = 0

		qf = max(nfa.K) + 1

		d = nfa.d

		d[(q0, EPSILON)] = {nfa.q0}
		d[(qf, EPSILON)] = {nfa.q0}

		for f in nfa.F:
			d.setdefault((f, EPSILON), set()).update({nfa.q0, qf})

		K = {q0, qf} | nfa.K

		return NFA(nfa.S, K, q0, d, {qf})

@dataclass
class QuestionMarkNFA(Regex):
	expr: Regex

	def thompson(self) -> NFA[int]:
		nfa = self.expr.thompson().remap_states(lambda s: s + 1)
		q0 = 0
		qf = max(nfa.K) + 1

		d = nfa.d

		d[(q0, EPSILON)] = {nfa.q0, qf}

		for f in nfa.F:
			d.setdefault((f, EPSILON), set()).update({nfa.q0, qf})

		K = {q0, qf} | nfa.K

		return NFA(nfa.S, K, q0, d, {qf})


@dataclass
class CapitalLetterNFA(Regex):
	def thompson(self) -> NFA[int]:
		S = set()
		for c in range(ord('A'), ord('Z') + 1):
			S.add(chr(c))

		K = {0, 1}
		q0 = 0
		d = {}

		for c in S:
			d[(0, c)] = {1}
		F = {1}
		return NFA(S, K, q0, d, F)

@dataclass
class LowerCaseLetterNFA(Regex):
	def thompson(self) -> NFA[int]:
		S = set()
		for c in range(ord('a'), ord('z') + 1):
			S.add(chr(c))
		K = {0, 1}
		q0 = 0
		d = {}

		for c in S:
			d[(0, c)] = {1}
		F = {1}
		return NFA(S, K, q0, d, F)
		
@dataclass
class DigitNFA(Regex):
	def thompson(self) -> NFA[int]:
		S = set()
		for c in range(ord('0'), ord('9') + 1):
			S.add(chr(c))
		K = {0, 1}
		q0 = 0
		d = {}

		for c in S:
			d[(0, c)] = {1}
		F = {1}
		return NFA(S, K, q0, d, F)

def build_concat_tree(nodes: List[Regex]) -> Regex:
	left = nodes[0]
	for right in nodes[1:]:
		left = ConcatNFA(left, right)
	return left

def build_union_tree(nodes: List[Regex]) -> Regex:
	left = nodes[0]
	for right in nodes[1:]:
		left = UnionNFA(left, right)
	return left


def parse_base_node(tok):
	if isinstance(tok, Char):
		return CharNFA(tok.value)
	elif isinstance(tok, Eps):
		return EpsilonNFA()
	elif isinstance(tok, CapitalLetters):
		return CapitalLetterNFA()
	elif isinstance(tok, LowerCaseLetters):
		return LowerCaseLetterNFA()
	elif isinstance(tok, Digits):
		return DigitNFA()

def apply_quantifier(node, quantifier):
		if isinstance(quantifier, KleenStar):
			return KleenStarNFA(node)
		elif isinstance(quantifier, Plus):
			return PlusNFA(node)
		elif isinstance(quantifier, QuestionMark):
			return QuestionMarkNFA(node)


def parse_regex(regex: str) -> Regex:
	parser = RegexParser(regex)
	
	concat_seq = []
	union_seq = []
	parenth_stack = []

	tok = parser.take_next_tok()

	while tok:
		if isinstance(tok, (Char, Eps, CapitalLetters, LowerCaseLetters, Digits)):
			node = parse_base_node(tok)
			# check for quantifiers
			if isinstance(parser.look_ahead(), (KleenStar, Plus, QuestionMark)):
				quantifier = parser.take_next_tok()
				node = apply_quantifier(node, quantifier)
			concat_seq.append(node)

		elif isinstance(tok, Union):
			if concat_seq:
				union_seq.append(build_concat_tree(concat_seq))
			concat_seq = []

		elif isinstance(tok, StartParenthesis):
			# save the context
			parenth_stack.append((concat_seq, union_seq))
			# build a new one
			concat_seq = []
			union_seq = []

		elif isinstance(tok, CloseParenthesis):
			# concat the last seq in the paranthesis
			last_seq = build_concat_tree(concat_seq)

			# add it to the union seq
			union_seq.append(last_seq)

			# unionize the seq
			node = build_union_tree(union_seq)
			# handle the qutifiers
			if isinstance(parser.look_ahead(), (KleenStar, Plus, QuestionMark)):
				quantifier = parser.take_next_tok()
				node = apply_quantifier(node, quantifier)

			# get the old context
			concat_seq, union_seq = parenth_stack.pop()
			concat_seq.append(node)

		# go next
		tok = parser.take_next_tok()

	# add to the union seq what we havent
	if concat_seq:
		union_seq.append(build_concat_tree(concat_seq))
	
	# unionize what we didnt
	return build_union_tree(union_seq)


# dfa = parse_regex("11*(00)*101(0|1)(0|1)*").thompson().subset_construction().minimize()
# for key, targets in dfa.d.items():
# 	print(f"{key}: {targets}")
# print(parse_regex("11*(00)*101(0|1)(0|1)*").thompson().subset_construction().minimize().d)