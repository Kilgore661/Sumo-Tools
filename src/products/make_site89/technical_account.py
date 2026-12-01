"""Page identities shared by the Technical Account's publication declarations."""

from dataclasses import dataclass
from pathlib import PurePosixPath


@dataclass(frozen=True)
class AccountSection:
    page_id: str
    label: str
    slug: str
    source: str
    number: int | None = None

    @property
    def heading(self) -> str:
        return f"{self.number}. {self.label}" if self.number is not None else self.label

    @property
    def output_path(self) -> str:
        return str(PurePosixPath("prose", "technical-account", f"{self.slug}.html"))


ACCOUNT_SOURCE = PurePosixPath("src/validation/elo89-expert-account-2")
ACCOUNT_CONTENTS = AccountSection(
    "elo89_technical_account", "Elo-89 Ratings", "contents", "00 Contents.md"
)


ACCOUNT_SECTIONS = (
    AccountSection("elo89_what_is", "What is Elo-89?", "what-is-elo89",
                   "01 What is Elo-89.md", 1),
    AccountSection("elo89_banzuke", "Isn’t that what the banzuke does?", "what-the-banzuke-does",
                   "02 Is the Banzuke a Rating System.md", 2),
    AccountSection("elo89_rating_system", "What is a rating system?", "what-is-a-rating-system",
                   "03 What is a Rating System.md", 3),
    AccountSection("elo89_mechanical", "Why a mechanically derived numerical system?",
                   "why-a-mechanical-system", "04 Why a Mechanical Numerical System.md", 4),
    AccountSection("elo89_ordinary_elo", "Ordinary Elo", "ordinary-elo", "05 Ordinary Elo.md", 5),
    AccountSection("elo89_competition", "The model of competition in Elo", "model-of-competition",
                   "06 The Model of Competition in Elo.md", 6),
    AccountSection("elo89_application", "Problems applying Elo to chess and sumo",
                   "problems-applying-elo", "07 Problems Applying Elo to Chess and Sumo.md", 7),
    AccountSection("elo89_family", "From Elo to Elo-like systems", "elo-like-systems",
                   "08 From Elo to Elo-like Systems.md", 8),
    AccountSection("elo89_exact_model", "The exact Elo-89 model", "exact-model",
                   "09 The Exact Elo-89 Model.md", 9),
    AccountSection("elo89_model_choices", "Why Elo-89 makes those choices", "model-choices",
                   "10 Why Elo-89 Makes Those Choices.md", 10),
    AccountSection("elo89_critique", "Critique of Elo-89", "critique", "11 Critique of Elo-89.md", 11),
    AccountSection("elo89_evidence", "What has and has not been established?", "evidence",
                   "12 What Has and Has Not Been Established.md", 12),
    AccountSection("elo89_alternatives", "Other choices are possible", "alternatives",
                   "13 Other Choices Are Possible.md", 13),
    AccountSection("elo89_p89_prior", "Appendix B. The Elo-89 Entrant Prior", "entrant-prior",
                   "Appendix B - The Elo-89 Entrant Prior.md"),
    AccountSection("elo89_research_guide", "Research and Implementation Guide", "research-guide",
                   "Appendix - Research and Implementation Guide.md"),
)

ACCOUNT_PAGES = (ACCOUNT_CONTENTS, *ACCOUNT_SECTIONS)
