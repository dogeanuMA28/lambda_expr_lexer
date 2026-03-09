from .Lexer import Lexer
from .Grammar import Grammar

class Parser():
	def __init__(self, lexer: Lexer, grammar: Grammar) -> None:
		self.lexer = lexer
		self.grammar = grammar

	
	def parse(self, input: str) -> str:
		tokens = self.lexer.lex(input)
		
		filtered_tokens = [t for t in tokens if t[0] != "SPACE"]
		
		back = self.grammar.cykParse(filtered_tokens)

		n = len(filtered_tokens)
		nonterminals = list({nonterminal for nonterminal, _, _ in self.grammar.R})
		S_index = nonterminals.index(self.grammar.S)

		return str(self.grammar.build_tree(n, 0, S_index, back, filtered_tokens))
