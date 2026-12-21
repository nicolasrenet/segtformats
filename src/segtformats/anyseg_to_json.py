#!/usr/bin/env python3
#
# Convert segmentation meta-data:
#  [ Alto, Page ] → JSON
#
#

import sys
import argparse
from pathlib import Path
import json
import re

from . import segtformats as sgf
from . import set_logging_level, logger


if __name__ == '__main__':
    main()

def main():

    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('file_paths', nargs='+', help="A JSON line segmentation file.")
    parser.add_argument('--out', choices=['','auto'], default='', help="Set to 'auto' for output to filename <input stem>.<output_suffix>; leave empty for standard output.")
    parser.add_argument('--input_suffix', default='', help="If empty, input file's suffix is determined by detected input format (.json or .xml)")
    parser.add_argument('--output_suffix', default='.json')
    parser.add_argument('--overwrite_existing', action='store_true', help="Overwrite an existing file.")
    parser.add_argument('--comment', type=str, default='', help="A text string to be added to the <comment> elt.")
    parser.add_argument('--verbosity', choices=[0,1,2,3], default=2, help="Verbosity levels: 0 (quiet), 1 (WARNING), 2 (INFO-default), 3 (DEBUG)")
    parser.add_argument('--repair', action='store_true', help="Repair a faulty dictionary (reassign lines to regions, fix region bounding boxes")
    parser.add_argument('--validate', action='store_true', help="Validate against a JSON schema.")

    args = parser.parse_args()
    
    set_logging_level( int(args.verbosity) )

    format_to_suffix = { sgf.SegFormat.PAGE: '.xml', sgf.SegFormat.ALTO: '.xml', sgf.SegFormat.JSON: '.json' }
    for file_path in args.file_paths:

        status_string=f"{file_path}: "

        segdict, _ = sgf.anyseg_to_dict( file_path )
        if not segdict:
            logger.info( status_string + '____' )
            continue
        status_string += 'C'

        if args.repair:
            segdict = sgf.json_doctor( segdict )
            status_string += 'R'

        if args.validate:
            if not sgf.json_validate( segdict ):
                logger.info( status_string + '__' )
                continue
            status_string += 'V'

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


        if not args.overwrite_existing and Path(out_path).exists():
            logger.info( status_string + "_ (file exists)".format( out_path ))
            continue
        with open(out_path, 'w') as json_outf:
            json_outf.write( segdict_str )
            logger.info( status_string + f"W → {out_path}")

    return 0
