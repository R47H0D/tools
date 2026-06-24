#!/usr/bin/env python3

import requests
import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import VT_API_KEY

BANNER = r"""
██╗   ██╗████████╗ ██████╗██╗   ██╗██████╗  ██████╗ ██████╗  ██████╗
██║   ██║╚══██╔══╝██╔════╝╚██╗ ██╔╝██╔══██╗██╔═══██╗██╔══██╗██╔════╝
██║   ██║   ██║   ██║      ╚████╔╝ ██████╔╝██║   ██║██████╔╝██║  ███╗
╚██╗ ██╔╝   ██║   ██║       ╚██╔╝  ██╔══██╗██║   ██║██╔══██╗██║   ██║
 ╚████╔╝    ██║   ╚██████╗   ██║   ██████╔╝╚██████╔╝██║  ██║╚██████╔╝
  ╚═══╝     ╚═╝    ╚═════╝   ╚═╝   ╚═════╝  ╚═════╝ ╚═╝  ╚═╝ ╚═════╝

                    VT CYBORG EDITION
              VirusTotal Subdomain Harvester
"""

HEADERS = {
    "x-apikey": VT_API_KEY,
    "User-Agent": "vtcyborg/1.0"
}

TIMEOUT = 30


def get_subdomains(domain):
    """
    Harvest all VT subdomains through pagination.
    """

    collected = set()

    url = f"https://www.virustotal.com/api/v3/domains/{domain}/subdomains?limit=40"

    while url:
        try:
            r = requests.get(
                url,
                headers=HEADERS,
                timeout=TIMEOUT
            )

            if r.status_code == 429:
                print(f"[!] Rate limited: {domain}")
                time.sleep(60)
                continue

            if r.status_code != 200:
                print(f"[!] HTTP {r.status_code} -> {domain}")
                break

            data = r.json()

            for item in data.get("data", []):
                sub = item.get("id")
                if sub:
                    collected.add(sub)

            url = data.get("links", {}).get("next")

            time.sleep(0.5)

        except requests.exceptions.RequestException as e:
            print(f"[!] Error: {domain} -> {e}")
            break

        except Exception as e:
            print(f"[!] Unexpected Error: {domain} -> {e}")
            break

    return domain, collected


def load_domains(file_path):
    domains = []

    try:
        with open(file_path, "r") as f:
            for line in f:
                line = line.strip()

                if line:
                    domains.append(line)

    except Exception as e:
        print(f"[!] Failed to read file: {e}")
        sys.exit(1)

    return domains


def save_results(results, outfile):

    with open(outfile, "w") as f:
        for sub in sorted(results):
            f.write(sub + "\n")

    print(f"\n[+] Saved {len(results)} subdomains -> {outfile}")


def process_domain(domain, output=None):

    print(f"\n[*] Enumerating: {domain}")

    _, subs = get_subdomains(domain)

    for sub in sorted(subs):
        print(sub)

    print(f"\n[+] {domain}: {len(subs)} unique subdomains")

    if output:
        save_results(subs, output)


def process_domain_list(domains, output=None):

    master = set()

    print(f"\n[*] Targets Loaded: {len(domains)}")

    with ThreadPoolExecutor(max_workers=5) as executor:

        futures = {
            executor.submit(get_subdomains, d): d
            for d in domains
        }

        for future in as_completed(futures):

            domain, subs = future.result()

            print(
                f"[+] {domain:<35} -> {len(subs)} subdomains"
            )

            master.update(subs)

    print(f"\n[+] Total Unique Subdomains: {len(master)}")

    for sub in sorted(master):
        print(sub)

    if output:
        save_results(master, output)


def main():

    parser = argparse.ArgumentParser(
        description="VirusTotal Subdomain Enumerator"
    )

    group = parser.add_mutually_exclusive_group(required=True)

    group.add_argument(
        "-d",
        "--domain",
        help="Single Domain"
    )

    group.add_argument(
        "-dl",
        "--domain-list",
        help="File containing domains"
    )

    parser.add_argument(
        "-o",
        "--output",
        help="Output File"
    )

    args = parser.parse_args()

    print(BANNER)

    if VT_API_KEY.strip() == "":
        print("[!] API key missing in config.py")
        sys.exit(1)

    if args.domain:
        process_domain(
            args.domain,
            args.output
        )

    elif args.domain_list:

        domains = load_domains(
            args.domain_list
        )

        process_domain_list(
            domains,
            args.output
        )


if __name__ == "__main__":
    main()
