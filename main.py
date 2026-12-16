# NetPulse
#   python main.py              -> menu
#   python main.py fitxer.csv   -> analitza el fitxer directament

import sys

from netpulse import cli, io_handler


def main():
    if len(sys.argv) > 1:
        try:
            cli.print_report(cli.run_analysis(sys.argv[1]))
        except (FileNotFoundError, io_handler.TraceFormatError) as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        cli.menu()


if __name__ == "__main__":
    main()
