from pydantic import BaseModel, Field

class PaperAnalysis(BaseModel):
    paper_id: str
    filename: str
    title: str
    research_problem_and_motivation: str = Field(..., description="Core problem and why it matters")
    main_objectives: list[str] = Field(default_factory=list)
    proposed_methodology: str
    models_algorithms_datasets: list[str] = Field(default_factory=list)
    experimental_setup: str
    key_findings_and_results: list[str] = Field(default_factory=list)
    limitations_and_future_directions: list[str] = Field(default_factory=list)
    main_contributions_and_novelty: list[str] = Field(default_factory=list)
    supporting_citations: list[str] = Field(default_factory=list)

class ComparisonRow(BaseModel):
    dimension: str
    per_paper: dict[str, str]

class PaperComparison(BaseModel):
    paper_titles: list[str]
    rows: list[ComparisonRow]
    executive_summary: str

class ResearchSynthesis(BaseModel):
    common_themes: list[str] = Field(default_factory=list)
    contradictory_findings: list[str] = Field(default_factory=list)
    research_gaps: list[str] = Field(default_factory=list)
    source_supported_observations: list[str] = Field(default_factory=list)
    ai_generated_research_directions: list[str] = Field(default_factory=list)
