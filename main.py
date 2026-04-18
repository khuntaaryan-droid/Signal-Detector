import concurrent.futures
import json
import os
import argparse
import dataclasses

from signals.mass_hiring import detect_mass_hiring


def main():
    parser = argparse.ArgumentParser(
        description="Signal Detector: Scans public sources for mass hiring signals."
    )

    parser.add_argument(
        "--input",
        type=str,
        default=os.path.join("data", "target_companies.json"),
        help="Path to the JSON file containing the list of target companies"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=os.path.join("data", "output.json"),
        help="Path where the final JSON results should be saved"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="Maximum age (in days) of news articles to consider"
    )

    args = parser.parse_args()
    print("Starting Signal Detection Run...\n")

    if not os.path.exists(args.input):
        print(f"Error: Could not find input file at {args.input}")
        return

    with open(args.input, 'r') as f:
        companies = json.load(f)

    print(f"Loaded {len(companies)} companies from '{args.input}'")
    print(f"Filtering for signals published in the last {args.days} days...\n")

    all_signals = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        future_to_company = {executor.submit(detect_mass_hiring, comp, args.days): comp for comp in companies}

        for future in concurrent.futures.as_completed(future_to_company):
            company = future_to_company[future]
            try:
                signal = future.result()
                if signal:
                    print(f"    -> [HIT] {company} signal detected! (Score: {signal.signal_score})")
                    all_signals.append(signal)
                else:
                    print(f"    -> [DONE] {company}: No signals found.")
            except Exception as exc:
                print(f"    -> [ERROR] {company} generated an exception: {exc}")

    print(f"\nFinished scanning. Found {len(all_signals)} total signals.")
    os.makedirs(os.path.dirname(args.output), exist_ok=True)

    with open(args.output, 'w') as f:
        output_data = [dataclasses.asdict(signal) for signal in all_signals]
        json.dump(output_data, f, indent=4)
    print(f"Results successfully saved to '{args.output}'")


if __name__ == "__main__":
    main()
