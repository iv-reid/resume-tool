"""
Token Cost Estimator for LLM Tasks
Provides utilities to estimate and track token costs for LLM-powered tasks.
"""

from typing import Dict, Any, Optional
from pathlib import Path


class TokenEstimator:
    """Estimates and tracks token costs for LLM tasks."""

    # Common LLM pricing per 1M tokens (approximate, as of common pricing)
    PRICING_TIERS = {
        'cursor': {
            'input': 0.00,  # Context provided
            'output': 0.00,  # Context provided
        },
        'claude-opus': {
            'input': 15.00,
            'output': 75.00,
        },
        'claude-sonnet': {
            'input': 3.00,
            'output': 15.00,
        },
        'claude-haiku': {
            'input': 0.25,
            'output': 1.25,
        },
        'gpt-4-turbo': {
            'input': 10.00,
            'output': 30.00,
        },
        'gpt-4': {
            'input': 30.00,
            'output': 60.00,
        },
        'gpt-3.5-turbo': {
            'input': 0.50,
            'output': 1.50,
        },
        'gemini-pro': {
            'input': 0.50,
            'output': 1.50,
        },
        'default': {
            'input': 5.00,
            'output': 15.00,
        }
    }

    @classmethod
    def estimate_task_cost(
        cls,
        task_description: str,
        instructions_length: Optional[int] = None,
        job_description_length: Optional[int] = None,
        context_files: Optional[list] = None,
        llm_provider: str = 'default'
    ) -> int:
        """
        Estimate token cost for a task before it starts.

        Args:
            task_description: Description of the task
            instructions_length: Length of instructions in characters
            job_description_length: Length of job description in characters
            context_files: List of context file paths
            llm_provider: LLM provider identifier

        Returns:
            Estimated token count
        """
        # Rough estimation: 1 token ≈ 4 characters for English text
        chars_per_token = 4

        # Base task description tokens
        task_tokens = len(task_description) // chars_per_token

        # Instructions tokens
        instruction_tokens = 0
        if instructions_length:
            instruction_tokens = instructions_length // chars_per_token
        elif Path('workspace/backlog/instructions').exists():
            # Try to estimate from typical instruction size
            instruction_tokens = 2000  # Average instruction set

        # Job description tokens
        job_tokens = 0
        if job_description_length:
            job_tokens = job_description_length // chars_per_token
        elif Path('workspace/input').exists():
            # Estimate from typical job description
            job_tokens = 3000

        # Context files tokens
        context_tokens = 0
        if context_files:
            for file_path in context_files:
                path = Path(file_path)
                if path.exists():
                    try:
                        content = path.read_text()
                        context_tokens += len(content) // chars_per_token
                    except Exception:
                        pass

        # Estimate output: typically 2-3x the input for resume generation
        input_tokens = task_tokens + instruction_tokens + job_tokens + context_tokens
        output_tokens = int(input_tokens * 2.5)  # Resume generation typically produces substantial output

        total_tokens = input_tokens + output_tokens

        return max(total_tokens, 100)  # Minimum 100 tokens

    @classmethod
    def calculate_cost(
        cls,
        input_tokens: int,
        output_tokens: int,
        llm_provider: str = 'default'
    ) -> Dict[str, Any]:
        """
        Calculate actual cost after task completion.

        Args:
            input_tokens: Number of input tokens used
            output_tokens: Number of output tokens generated
            llm_provider: LLM provider identifier

        Returns:
            Dictionary with cost breakdown
        """
        # Get pricing tier
        pricing = cls.PRICING_TIERS.get(llm_provider, cls.PRICING_TIERS['default'])

        # Calculate costs
        input_cost_per_million = pricing['input']
        output_cost_per_million = pricing['output']

        input_cost = (input_tokens / 1_000_000) * input_cost_per_million
        output_cost = (output_tokens / 1_000_000) * output_cost_per_million
        total_cost = input_cost + output_cost

        return {
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'total_tokens': input_tokens + output_tokens,
            'input_cost_usd': input_cost,
            'output_cost_usd': output_cost,
            'total_cost_usd': total_cost,
            'llm_provider': llm_provider
        }

    @classmethod
    def normalize_provider(cls, provider: Optional[str]) -> str:
        """
        Normalize provider name to pricing tier.

        Args:
            provider: Raw provider name

        Returns:
            Normalized provider name for pricing lookup
        """
        if not provider:
            return 'default'

        provider_lower = provider.lower()
        
        if 'cursor' in provider_lower:
            return 'cursor'
        elif 'claude' in provider_lower:
            if 'opus' in provider_lower:
                return 'claude-opus'
            elif 'sonnet' in provider_lower:
                return 'claude-sonnet'
            elif 'haiku' in provider_lower:
                return 'claude-haiku'
            else:
                return 'claude-sonnet'  # Default Claude
        elif 'gpt-4' in provider_lower or 'openai' in provider_lower or 'codex' in provider_lower:
            if 'turbo' in provider_lower:
                return 'gpt-4-turbo'
            else:
                return 'gpt-4'
        elif 'gpt-3.5' in provider_lower:
            return 'gpt-3.5-turbo'
        elif 'gemini' in provider_lower:
            return 'gemini-pro'
        else:
            return 'default'

    @classmethod
    def get_estimated_cost_usd(
        cls,
        estimated_tokens: int,
        llm_provider: str = 'default'
    ) -> float:
        """
        Convert estimated token count to USD cost.

        Args:
            estimated_tokens: Estimated token count
            llm_provider: LLM provider identifier

        Returns:
            Estimated cost in USD
        """
        pricing = cls.PRICING_TIERS.get(llm_provider, cls.PRICING_TIERS['default'])
        
        # Average of input/output pricing for estimation
        avg_cost_per_million = (pricing['input'] + pricing['output']) / 2
        
        estimated_cost = (estimated_tokens / 1_000_000) * avg_cost_per_million
        
        return max(estimated_cost, 0.00)  # Never negative

