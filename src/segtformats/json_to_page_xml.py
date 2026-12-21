#!/usr/bin/env python3
"""
Script for JSON -> PageXML conversion.

"""

import sys
import argparse
import json
import re
from pathlib import Path
from datetime import datetime


from . import segtformats as sgf
from . import set_logging_level, logger


if __name__ == '__main__':
    main()

def main():
    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('file_paths', nargs='+', help="Input files in ALTO format.")
    parser.add_argument('--out', choices=['','auto'], default='', help="Set to 'auto' for output to filename <input stem>.<output_suffix>; leave empty for standard output.")
    parser.add_argument('--input_suffix', default='.json')
    parser.add_argument('--output_suffix', default='.xml')
    parser.add_argument('--drop_transcription', action='store_true', help="Drop text content from the line, if it exists")
    parser.add_argument('--overwrite_existing', action='store_true', help="Overwrite an existing file.")
    parser.add_argument('--comment', type=str, default='', help="A text string to be added to the <comment> elt.")
    parser.add_argument('--verbosity', choices=[0,1,2,3], default=2, help="Verbosity levels: 0 (quiet), 1 (WARNING), 2 (INFO-default), 3 (DEBUG)")

    args=parser.parse_args()

    set_logging_level( args.verbosity ) 

    for file_path in args.file_paths:
        file_path=Path( file_path )
        xml_path = file_path.with_suffix('.xml')

        segformat = sgf.get_format( file_path )

        if segformat != sgf.SegFormat.JSON:
            logger.warning(f"Input file {file_path} is not a valid JSON segmentation file. Skipping.")
            continue
        with open( file_path, 'r') as json_if:
            logger.info( file_path )
            segdict = json.load( json_if )
            segdict['metadata'].update( {'created': str(datetime.now().isoformat('T','seconds')), 'creator': __file__ })
            if args.comment:
                segdict['metadata']['comments']=args.comment

            if not args.out:
                sgf.page_xml_from_segmentation_dict( segdict, '', with_text=(not args.drop_transcription) )
                continue

            out_path = ''
            if args.out == 'auto':
                if not re.search( r'{}$'.format(args.input_suffix), Path(file_path).name):
                    logger.warning(f"Input file path '{file_path.name}' does not match input suffix '{args.input_suffix}': output aborted.")
                    continue
                out_path = Path(re.sub(r'{}$'.format( args.input_suffix ), args.output_suffix, str(file_path) )) 
            logger.debug(f"Output file = {out_path}")

            if not args.overwrite_existing and out_path.exists():
                logger.info("File {} exists: skipping.".format( out_path ))
                continue
            sgf.page_xml_from_segmentation_dict( segdict, out_path, with_text=args.with_transcription ) 
            


    return 0
