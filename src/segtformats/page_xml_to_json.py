#!/usr/bin/env python3
"""
PageXML -> JSON conversion.
"""

import sys
import argparse
import json
import re
from pathlib import Path
from typing import Union, Any

from jsonschema import validate

from . import segtformats as sgf
from . import set_logging_level, logger


if __name__ == '__main__':
    main()


def main():

    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('file_paths', nargs='+', help="Input files (PageXML)")
    parser.add_argument('--out', type=str, choices=['','auto'], default='', help="Set to 'auto' for output to filename <input stem>.<output_suffix>; leave empty for standard output.")
    parser.add_argument('--input_suffix', default='.xml')
    parser.add_argument('--output_suffix', default='.json')
    parser.add_argument('--drop_transcription', action='store_true', help="Drop text content from the line, if it exists.")
    parser.add_argument('--overwrite_existing', action='store_true', help="Overwrite an existing file.")
    parser.add_argument('--comment', type=str, default='', help="A text string to be added to the <comment> elt."),
    parser.add_argument('--verbosity', choices=[0,1,2,3], default=2, help="Verbosity levels: 0 (quiet), 1 (WARNING), 2 (INFO-default), 3 (DEBUG)")
    parser.add_argument('--repair', action='store_true', help="Repair a faulty dictionary (reassign lines to regions, fix region bounding boxes")
    parser.add_argument('--validate', action='store_true', help="Validate against a JSON schema.")

    args = parser.parse_args()

    set_logging_level( args.verbosity )

    for file_path in args.file_paths:

        logger.info(file_path)

        input_format = sgf.get_format( file_path )
        if input_format != sgf.SegFormat.PAGE:
            logger.error(f"File is not a PAGE file (format={input_format}): skipping.")
            continue
        segdict = sgf.segmentation_dict_from_page_xml( file_path, get_text=(not args.drop_transcription) )

        if args.repair:
            segdict = sgf.json_doctor( segdict, verbose=(True if int(args.verbosity) >= 3 else False) )

        # Raise an exception if invalid
        if args.validate:
            sgf.json_validate( segdict )

        segdict_str = json.dumps( segdict, indent=2 )

        if not args.out:
            print( segdict_str )
            continue

        out_path = ''
        if args.out == 'auto':
            if not re.search( r'{}$'.format(args.input_suffix), Path(file_path).name):
                logger.warning(f"Input file path '{Path(file_path).name}' does not match input suffix '{args.input_suffix}': output aborted.")
                continue
            out_path = Path(re.sub(r'{}$'.format( args.input_suffix ), args.output_suffix, file_path )) 
        logger.debug(f"Output file = {out_path}")

        if not args.overwrite_existing and out_path.exists():
            logger.info("File {} exists: skipping.".format( out_path ))
            continue
        with open(out_path, 'w') as json_outf:
            json_outf.write( segdict_str )

    return 0
