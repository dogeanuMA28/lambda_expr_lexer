from .DFA import DFA

from dataclasses import dataclass
from collections.abc import Callable

EPSILON = ''


@dataclass
class NFA[STATE]:
	S: set[str]
	K: set[STATE]
	q0: STATE
	d: dict[tuple[STATE, str], set[STATE]]
	F: set[STATE]

	def epsilon_closure(self, state: STATE) -> set[STATE]:
		closure = set()
		closure.add(state)
		s = [state]
		
		while s:
			popped_state = s.pop()
			for eps_trans in self.d.get((popped_state, EPSILON), set()):
				if eps_trans not in closure:
					closure.add(eps_trans)
					s.append(eps_trans)
		
		return closure

	def subset_construction(self) -> DFA[frozenset[STATE]]:
		q0 = frozenset(self.epsilon_closure(self.q0))

		new_K = set()
		new_d = {}
		new_F = set()
		s = [q0]
		# add the new starting state
		new_K.add(q0)

		while s:
			q = s.pop()

			# check if we have a final state in the closure
			for state in q:
				if state in self.F:
					new_F.add(q)

			for c in self.S:
				q_next = set()
				for state in q:
					q_next.update(self.d.get((state, c), set()))

				closure = set()				
				for next_state in q_next:
					closure.update(self.epsilon_closure(next_state))
				closure = frozenset(closure)

				# check if we got the closure already
				if closure not in new_K:
					new_K.add(closure)
					s.append(closure)

				new_d[(q, c)] = closure


		return DFA(self.S, new_K, q0, new_d, new_F)

	def remap_states(self, f: 'Callable[[STATE], OTHER_STATE]') -> 'NFA[OTHER_STATE]':
		new_K = set()
		for state in self.K:
			new_K.add(f(state))

		new_q0 = f(self.q0)

		new_d = {}
		for (state, symbol), targets in self.d.items():
			key = (f(state), symbol)

			if key not in new_d:
				new_d[key] = set()

			for target in targets:
				new_target = f(target)
				new_d[key].add(new_target)

		new_F = set()
		for state in self.F:
			new_F.add(f(state))

		return NFA(self.S, new_K, new_q0, new_d, new_F)

