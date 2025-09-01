import argparse
import colorama
import asyncio
import os
from src.print_handler import PrintHandler
from src.http_handler import HTTPHandler
from src.scanner import Scanner
from src.googlesearch import search
from src.utils.urls import filter_duplicate_urls
from src.utils.files import read_file_lines
from src.utils.banner import print_banner, print_disclaimer

def parse_args():
    parser = argparse.ArgumentParser()
    
    parser.add_argument(
        "-q", "--query",
        type=str,
        help="Query to search"
    )

    parser.add_argument(
        "-c", "--max-con-req",
        type=int, default=5,
        help="Maximum number of concurrent connections (default: 5)"
    )

    parser.add_argument(
        "-s", "--start-result",
        type=int,
        default=0,
        help="Starting index of results to scan (default: 0)"
    )

    parser.add_argument(
        "-n", "--num-results",
        type=int, default=30,
        help="Number of results to retrieve starting from the start index (default: 30)"
    )

    parser.add_argument(
        "-u", "--urls",
        nargs='+',
        help=f"Specific url(s) to scan"
    )

    parser.add_argument(
        "-f", "--file",
        type=str,
        help="File containing URLs (one per line)"
    )

    parser.add_argument(
        "-p", "--params",
        type=str,
        help="File containing hidden parameters (one per line)"
    )

    parser.add_argument(
        "-k", "--param-chunk-size",
        type=int, default=30,
        help="Size of parameter chunks to scan (default: 30)"
    )

    parser.add_argument(
        "-o", "--output",
        type=str,
        help="Path to where reflections will be saved"
    )

    return parser.parse_args()

def get_urls_from_args(args):
    urls = []
    
    # Get urls(s) from args
    if args.urls:
        urls.extend([url for url in args.urls])

    # Get url(s) from file
    if args.file:
        file_urls = read_file_lines(args.file)
        if file_urls:
            urls.extend(file_urls)
        else:
            PrintHandler.print_message(f"Input urls file (-f) does not exist or is empty.", "!", "red")

    # Get url(s) from Google
    if args.query:
        PrintHandler.print_message(f"Searching Google for urls...", "~", "blue")
        search_results = list(search(
            query=args.query,
            start=args.start_result,
            stop=args.start_result+args.num_results)
        )
        urls.extend(search_results)

    # Filter "duplicate" urls
    return filter_duplicate_urls(urls)

async def main():
    colorama.init()
    
    print_banner()
    print_disclaimer()
    
    args = parse_args()

    # Set maximum number of con-current requests
    HTTPHandler.init_semaphore(args.max_con_req)

    # Get hidden parameters (if passed)
    hidden_params = []
    if args.params:
        hidden_params = read_file_lines(args.params)
        if not hidden_params:
            PrintHandler.print_message(f"Hidden parameter file (-p) does not exist or is empty.", "~", "red")

    urls = get_urls_from_args(args)
    if not len(urls):
        PrintHandler.print_message("Zero urls.", "!", "red")
        return

    PrintHandler.print_message(f"Scanning {len(urls)} urls...", "~", "blue")

    # Scan url(s)
    reflections = await Scanner.scan_urls(urls, hidden_params, args.param_chunk_size)

    # Print input reflections (if any)
    for reflection in reflections:
        PrintHandler.print_message(f"Possible XSS: {reflection.url}", "+", "green")
        PrintHandler.print_message(f"Vector: {reflection.param}={reflection.payload}", "+", "green")

    # Output reflections to file (if any)
    if args.output and reflections:
        with open(args.output, "a") as f:
            for reflection in reflections:
                f.write(f"Possible XSS: {reflection.url}\n")
                f.write(f"Vector: {reflection.param}={reflection.payload}\n\n")
        PrintHandler.print_message(f"Result(s) saved to {args.output}.", "~", "blue")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        PrintHandler.print_message("Exiting...", "~", "blue")
