#!/bin/bash

# Check if exactly one argument (domain) is provided
if [ "$#" -ne 1 ]; then
  echo "Usage: $0 domain"
  exit 1
fi

domain="$1"
wordlist="dork.wordlist.txt"

if [ ! -f "$wordlist" ]; then
  echo "Error: $wordlist not found!"
  exit 1
fi

current_label=""
declare -a queries=()

print_queries() {
  if [ "${#queries[@]}" -eq 0 ]; then
    return
  fi

  # Print a blank line before label for easy copying
  echo

  # Color codes
  CYAN_BOLD="\033[1;36m"
  GREEN="\033[0;32m"
  NC="\033[0m" # No Color

  echo -e "${CYAN_BOLD}=== $current_label ===${NC}"
  for q in "${queries[@]}"; do
    # URL encode the query string for safety
    if command -v python3 &> /dev/null; then
      encoded_query=$(python3 -c "import urllib.parse; print(urllib.parse.quote('''$q'''))")
    else
      # fallback: replace spaces with + and leave others as is (less safe)
      encoded_query="${q// /+}"
    fi
    echo -e "${GREEN}https://www.google.com/search?q=$encoded_query${NC}"
  done
  echo
  queries=()
}

while IFS= read -r line || [ -n "$line" ]; do
  # Trim leading/trailing whitespace
  line="${line#"${line%%[![:space:]]*}"}"
  line="${line%"${line##*[![:space:]]}"}"

  # Skip empty lines
  if [ -z "$line" ]; then
    continue
  fi

  # If line is a comment header starting with #
  if [[ "$line" =~ ^# ]]; then
    # Print previous label queries if any
    if [ -n "$current_label" ]; then
      print_queries
    fi
    # Remove leading # and spaces for label
    current_label="${line#\#}"
    current_label="${current_label#"${current_label%%[![:space:]]*}"}"
    continue
  fi

  # Replace {domain} with input domain
  query="${line//\{domain\}/$domain}"

  # Append to queries array
  queries+=("$query")

done < "$wordlist"

# Print last label queries
if [ -n "$current_label" ]; then
  print_queries
fi
