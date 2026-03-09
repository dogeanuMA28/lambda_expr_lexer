from collections.abc import Callable
from dataclasses import dataclass
from itertools import product
import pandas as pd
from typing import TypeVar
from functools import reduce

STATE = TypeVar('STATE')
EPSILON = ''

@dataclass
class DFA[STATE]:
	S: set[str]
	K: set[STATE]
	q0: STATE
	d: dict[tuple[STATE, str], STATE]
	F: set[STATE]

	def accept(self, word: str) -> bool:
		q = self.q0

		for c in word:
			# check if c is in sigma
			if c not in self.S:
				return False
			# if it is try to go in the next transition
			if (q, c) in self.d:
				q = self.d[q, c]
			else:
				return False
			
		if q in self.F:
			return True
		
		return False

	def delta_inverse(self, c: str, Q: set[STATE]) -> set[STATE]:
		states = set()
		for q in self.K:
			if (q, c) in self.d and self.d[(q, c)] in Q:
				states.add(q)
		return states

	def minimize(self) -> 'DFA[STATE]':
		p = [self.F, self.K - self.F]
		w = [self.F, self.K - self.F]

		while w:
			q = w.pop()
			for c in self.S:
				x = self.delta_inverse(c, q)
				new_p = []
				for r in p:
					r1 = r & x
					r2 = r - x
					if r1 and r2:
						new_p.append(r1)
						new_p.append(r2)
						if r in w:
							w.remove(r)
							w.append(r1)
							w.append(r2)
						elif len(r1) <= len(r2):
							w.append(r2)
						else:
							w.append(r1)
					else:
						new_p.append(r)
				p = new_p

		# create the new dfa
		new_mapping = {}
		for entry in p:
			if not entry:
				continue
			next_hop = min(entry)
			for q in entry:
				new_mapping[q] = next_hop

		new_K = set()
		for q in self.K:
			new_K.add(new_mapping[q])

		new_q0 = new_mapping[self.q0]

		new_F = set()
		for q in  self.F:
			new_F.add(new_mapping[q])

		new_d = {}

		for (q, c), q2 in self.d.items():
			new_d[new_mapping[q], c] = new_mapping[q2]

		return DFA(self.S, new_K, new_q0, new_d, new_F)
		
	def remap_states[OTHER_STATE](self, f: Callable[[STATE], 'OTHER_STATE']) -> 'DFA[OTHER_STATE]':
		return self
	
	