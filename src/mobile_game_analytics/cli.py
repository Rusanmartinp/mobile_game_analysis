"""Command-line interface for the analytics workflow."""

import argparse

from mobile_game_analytics.analytics.experiments import analyze_binary_experiment
from mobile_game_analytics.analytics.kpis import calculate_group_kpis, calculate_kpis
from mobile_game_analytics.analytics.queries import fetch_players
from mobile_game_analytics.database import get_engine
from mobile_game_analytics.ingestion.loader import ingest_csv
from mobile_game_analytics.models import Base


def build_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser."""
    parser = argparse.ArgumentParser(description="Mobile Game Analytics CLI")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init-db", help="Create database tables")
    ingest_parser = commands.add_parser("ingest", help="Validate and ingest source CSV")
    ingest_parser.add_argument("--file", required=True)
    commands.add_parser("report", help="Print product KPIs")
    experiment_parser = commands.add_parser("experiment", help="Run a retention A/B test")
    experiment_parser.add_argument(
        "--metric", choices=["retention_1", "retention_7"], default="retention_7"
    )
    experiment_parser.add_argument("--alpha", type=float, default=0.05)
    return parser


def main() -> None:
    """Run the selected CLI command."""
    args = build_parser().parse_args()
    engine = get_engine()
    try:
        if args.command == "init-db":
            Base.metadata.create_all(engine)
            print("Database tables created.")
        elif args.command == "ingest":
            count = ingest_csv(args.file, engine)
            print(f"Loaded {count:,} player records.")
        elif args.command == "report":
            data = fetch_players(engine)
            print("Overall KPIs")
            for key, value in calculate_kpis(data).items():
                print(
                    f"{key:>20}: {value:,.4f}"
                    if isinstance(value, float)
                    else f"{key:>20}: {value:,}"
                )
            print("\nKPIs by experiment group")
            print(calculate_group_kpis(data).to_string(index=False))
        elif args.command == "experiment":
            result = analyze_binary_experiment(fetch_players(engine), args.metric, alpha=args.alpha)
            print(f"Metric: {result.metric}")
            print(f"Control: {result.control_rate:.2%} (n={result.control_n:,})")
            print(f"Treatment: {result.treatment_rate:.2%} (n={result.treatment_n:,})")
            print(f"Absolute lift: {result.absolute_lift:+.2%}")
            print(
                f"Relative lift: {result.relative_lift:+.2%}"
                if result.relative_lift is not None
                else "Relative lift: n/a"
            )
            print(f"95% CI: [{result.ci_lower:+.2%}, {result.ci_upper:+.2%}]")
            print(f"z-statistic: {result.z_statistic:.4f}")
            print(f"p-value: {result.p_value:.6g}")
            print(f"Significant at alpha={args.alpha:.2f}: {result.p_value < args.alpha}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
