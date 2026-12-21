#!/usr/bin/env python3
"""
PageXML -> JSON conversion.
"""

import sys
import argparse
from pathlib import Path

from . import segtformats as sgf
from . import set_logging_level, logger


if __name__ == '__main__':
    main()


def main():

    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('file_paths', nargs='+', help="Input files in PageXML format.")
    parser.add_argument('--overwrite_existing', action='store_true', help="Overwrite an existing file.")
    parser.add_argument('--comment', type=str, default='', help="A text string to be added to the <comment> elt.")
    parser.add_argument('--verbosity', choices=[0,1,2,3], default=2, help="Verbosity levels: 0 (quiet), 1 (WARNING), 2 (INFO-default), 3 (DEBUG)")

    args = parser.parse_args()

    set_logging_level( int(args.verbosity) )

    for file_path in args.file_paths:

        logger.info(file_path)

        created=sgf.page_xml_split( file_path, overwrite_existing=args.overwrite_existing )
        filenames = '\n'.join(created)
        logger.info(f"Created:\n{filenames}")
