from __future__ import annotations

import re
import unicodedata
from typing import Iterable

import pandas as pd


STOPWORDS = {
	"a",
	"aos",
	"as",
	"ao",
	"com",
	"da",
	"das",
	"de",
	"do",
	"dos",
	"em",
	"entre",
	"eu",
	"ha",
	"isso",
	"mas",
	"na",
	"nas",
	"no",
	"nos",
	"o",
	"os",
	"para",
	"por",
	"qual",
	"quais",
	"que",
	"quem",
	"sobre",
	"um",
	"uma",
	"como",
	"quanto",
	"quantos",
	"quantas",
	"onde",
	"quando",
	"why",
	"what",
	"the",
	"is",
	"are",
	"of",
	"to",
	"in",
	"on",
}

DEFAULT_PRIORITY_COLUMNS = [
	"regiao_geografica",
	"uf",
	"municipio",
	"nivel_agregacao",
	"nivel_ensino",
	"aba",
	"codigo_municipio",
	"total",
]

QUESTION_COLUMN_HINTS = {
	"sexo": ["feminino_total", "masculino_total"],
	"genero": ["feminino_total", "masculino_total"],
	"mulher": ["feminino_total", "feminino_branca", "feminino_preta", "feminino_parda", "feminino_amarela", "feminino_indigena"],
	"homem": ["masculino_total", "masculino_branca", "masculino_preta", "masculino_parda", "masculino_amarela", "masculino_indigena"],
	"cor": ["feminino_branca", "feminino_preta", "feminino_parda", "feminino_amarela", "feminino_indigena", "masculino_branca", "masculino_preta", "masculino_parda", "masculino_amarela", "masculino_indigena"],
	"raca": ["feminino_branca", "feminino_preta", "feminino_parda", "feminino_amarela", "feminino_indigena", "masculino_branca", "masculino_preta", "masculino_parda", "masculino_amarela", "masculino_indigena"],
}


def normalize_text(value: object) -> str:
	text = str(value).lower().strip()
	normalized = unicodedata.normalize("NFKD", text)
	return "".join(char for char in normalized if not unicodedata.combining(char))


def extract_query_terms(question: str) -> list[str]:
	terms = re.findall(r"[\wÀ-ÿ]+", question.lower())
	cleaned_terms = []
	for term in terms:
		normalized_term = normalize_text(term)
		if len(normalized_term) < 3 or normalized_term in STOPWORDS:
			continue
		cleaned_terms.append(normalized_term)
	return cleaned_terms


def select_relevant_columns(df: pd.DataFrame, question: str, max_columns: int = 8) -> list[str]:
	terms = extract_query_terms(question)
	selected: list[str] = []

	if "total" in df.columns:
		selected.append("total")

	for term in terms:
		for hinted_column in QUESTION_COLUMN_HINTS.get(term, []):
			if hinted_column in df.columns and hinted_column not in selected:
				selected.append(hinted_column)

	for column in DEFAULT_PRIORITY_COLUMNS:
		if len(selected) >= max_columns:
			break
		if column in df.columns and column not in selected:
			selected.append(column)

	scored_columns: list[tuple[int, str]] = []
	for column in df.columns:
		if column in selected:
			continue

		normalized_column = normalize_text(column)
		score = sum(1 for term in terms if term in normalized_column)
		if score > 0:
			scored_columns.append((score, column))

	scored_columns.sort(key=lambda item: (-item[0], item[1]))

	for _, column in scored_columns:
		if column not in selected:
			selected.append(column)
		if len(selected) >= max_columns:
			return selected[:max_columns]

	if len(selected) < max_columns:
		for column in df.columns:
			if column not in selected:
				selected.append(column)
			if len(selected) >= max_columns:
				break

	return selected[:max_columns]


def _format_value(value: object, max_chars: int) -> str:
	if pd.isna(value):
		return "n/d"

	if isinstance(value, int):
		return str(value)

	if isinstance(value, float):
		if value.is_integer():
			return str(int(value))
		return f"{value:.2f}".rstrip("0").rstrip(".")

	text = str(value).strip()
	if len(text) > max_chars:
		return text[: max_chars - 1].rstrip() + "…"
	return text


def score_rows(df: pd.DataFrame, question: str, columns: Iterable[str]) -> pd.Series:
	terms = extract_query_terms(question)
	if not terms:
		return pd.Series(0, index=df.index, dtype=int)

	scored = pd.Series(0, index=df.index, dtype=int)
	for column in columns:
		if column not in df.columns:
			continue

		normalized_series = df[column].fillna("").map(normalize_text)
		for term in terms:
			scored += normalized_series.str.contains(re.escape(term), regex=True, na=False).astype(int)

	return scored


def build_compact_context(
	df: pd.DataFrame,
	question: str,
	max_rows: int = 4,
	max_columns: int = 8,
	max_value_chars: int = 28,
) -> tuple[pd.DataFrame, str, list[str]]:
	columns = select_relevant_columns(df, question, max_columns=max_columns)
	working_frame = df.loc[:, columns].copy()
	scores = score_rows(working_frame, question, columns)

	if scores.max() > 0:
		working_frame = working_frame.loc[scores.sort_values(ascending=False).index]
	elif "total" in working_frame.columns:
		working_frame = working_frame.sort_values(by="total", ascending=False)

	working_frame = working_frame.drop_duplicates().head(max_rows)

	header = "Colunas: " + ", ".join(columns)
	lines: list[str] = [header]
	for position, (_, row) in enumerate(working_frame.iterrows(), start=1):
		row_parts = []
		for column in columns:
			row_parts.append(_format_value(row[column], max_value_chars))
		lines.append(f"{position}. " + " | ".join(row_parts))

	context = "\n".join(lines)
	return working_frame, context, columns
