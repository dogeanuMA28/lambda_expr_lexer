from .ParseTree import ParseTree
EPSILON = ""

class Grammar:

	@classmethod
	def fromFile(cls, file_name: str):
		with open(file_name, 'r') as f:
			V = set()
			R = set()
			S = None
			line = f.readline().strip()
			while line:
				v, rest = line.split(": ")
				V.add(v)
				if not S:
					S = v

				alternatives = rest.split("|")
				for alt in alternatives:
					if " " in alt:
						n1, n2 = alt.split(" ")
						V.add(n1)
						V.add(n2)
						R.add((v, n1, n2))
					else: 
						V.add(alt)
						R.add((v, alt, None))
			
				line = f.readline().strip()

		return cls(V, R, S)
	
	def __init__(self, V: set[str], R: set[tuple[str, str, str|None]], S: str):
		self.V = V # multimea de neterminali si terminali
		self.R = R # regulile (in FNC)
		self.S = S # simbolul de start

	def cykParse(self, w: list[tuple[str, str]]):
		n = len(w)

		nonterminals = list({nonterminal for nonterminal, _, _ in self.R})

		r = len(nonterminals)

		P = [[[False for _ in range(r)] for _ in range(n)] for _ in range(n)]
		back = [[[[] for _ in range(r)] for _ in range(n)] for _ in range(n)]

		for s in range(1, n + 1):
			for (A, B, C) in self.R:
				if C is None and B == w[s - 1][0]:
					v = nonterminals.index(A)
					P[0][s - 1][v] = True

		for l in range(2 , n + 1):
			for s in range(1, n - l + 2):
				for p in range(1, l):
					for (A, B, C) in self.R:
						if C is not None:
							a = nonterminals.index(A)
							b = nonterminals.index(B)
							c = nonterminals.index(C)
							if P[p - 1][s - 1][b] and P[l - p - 1][s + p - 1][c]:
								P[l - 1][s - 1][a] = True
								back[l - 1][s - 1][a].append((p, b, c))					

		S_index = nonterminals.index(self.S)

		if P[n - 1][0][S_index]:
			return back
		
		return "not a member of language"
	
	def build_tree(self, l, s, a, back, w):
		nonterminals = list({nonterminal for nonterminal, _, _ in self.R})
		A = nonterminals[a]

		if l == 1:
			return ParseTree(A, w[s])
		
		root = ParseTree(A, None)

		p, b, c = back[l - 1][s][a][0]

		left = self.build_tree(p, s, b, back, w)

		right = self.build_tree(l - p, s + p, c, back, w)

		root.add_children(left)
		root.add_children(right)

		return root
