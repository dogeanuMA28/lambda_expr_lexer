from .Regex import Regex, parse_regex
from .NFA import NFA, EPSILON
from functools import reduce

class Lexer:
	def __init__(self, spec: list[tuple[str, str]]) -> None:
		self.spec = spec
		nfas = []

		# build nfa for each regex
		for _, regex in spec:
			nfa = parse_regex(regex).thompson()
			nfas.append(nfa)

		# list to keep track of token and its associated final states
		tokens_final_states = []

		# combine all the nfas int one
		offset = 1
		q0 = 0

		S = set()
		K = {q0}
		d = {}
		F = set()

		# initialize eps transition from the new q0
		d[(q0, EPSILON)] = set()

		for nfa in nfas:
			remapped_nfa = nfa.remap_states(lambda s: s + offset)
			offset = max(remapped_nfa.K) + 1

			S |= remapped_nfa.S
			K |= remapped_nfa.K
			F |= remapped_nfa.F

			tokens_final_states.append(remapped_nfa.F)
			
			# eps trans to the nfa
			d[(q0, EPSILON)].add(remapped_nfa.q0)
			# add the transitions of the nfa
			d.update(remapped_nfa.d)

		# construct the final nfa then create dfa
		nfa_final = NFA(S, K, q0, d, F)

		self.tokens_final_states = tokens_final_states

		self.dfa = nfa_final.subset_construction()#.minimize()
	
	def lex(self, word: str) -> list[tuple[str, str]]:
		pairs = []
		i = 0
		n = len(word)

		while i < n:
			curr_state = self.dfa.q0
			# last accepted pair (token, lexeme)
			last_accepted = None
			last_idx = i
			while last_idx < n and (curr_state, word[last_idx]) in self.dfa.d and self.dfa.d[((curr_state, word[last_idx]))] != frozenset():
				curr_state = self.dfa.d[(curr_state, word[last_idx])]
				last_idx += 1

				# if the state is a final state
				if curr_state in self.dfa.F:
					# find which token it is
					for idx in range(len(self.spec)):
						token, _ = self.spec[idx]
						if curr_state & self.tokens_final_states[idx]:
							last_accepted = (token, word[i:last_idx])
							break

			# if we founf no matches
			if last_accepted is None:
				is_eof = last_idx == n

				failure = word[:last_idx]

				lines = failure.split('\n')
				
				line_no = len(lines) - 1

				for i in range(len(lines) - 1):
					last_idx -= (len(lines[i]) + 1)

				if is_eof:
					return [("", f"No viable alternative at character EOF, line {line_no}")]
				return [("", f"No viable alternative at character {last_idx}, line {line_no}")]

			pairs.append(last_accepted)
			last_accepted_word = last_accepted[1]
			i = i + len(last_accepted_word)
				

		return pairs
