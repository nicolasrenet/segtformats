#!/usr/bin/env python3
"""
JSON -> JSON conversion

Read a JSON segmentation file, with a choice of options:

+ repair a faulty file
+ remove transcription data
+ add a comment
"""

import sys
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

from . import segtformats as sgf
from . import set_logging_level, logger


if __name__ == '__main__':
    main()

def main():

    parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('file_paths', nargs='+', help="Input files (JSON).")
    parser.add_argument('--out', choices=['','auto'], default='', help="Set to 'auto' for output to filename <input stem>.<output_suffix>; leave empty for standard output.")
    parser.add_argument('--input_suffix', default='.lines.pred.json')
    parser.add_argument('--output_suffix', default='.json')
    parser.add_argument('--overwrite_existing', action='store_true', help="Overwrite an existing file.")
    parser.add_argument('--drop_transcription', action='store_true', help="Drop text content from the line, if it exists")
    parser.add_argument('--comment', type=str, default='', help="A text string to be added to the <comment> elt.")
    parser.add_argument('--verbosity', choices=[0,1,2,3], default=2, help="Verbosity levels: 0 (quiet), 1 (WARNING), 2 (INFO-default), 3 (DEBUG)")
    parser.add_argument('--repair', action='store_true', help="Repair a faulty dictionary (reassign lines to regions, fix region bounding boxes")
    parser.add_argument('--diagnose', action='store_true', help="If True, just detect potential issues with the segmentation data")
    parser.add_argument('--validate', action='store_true', help="Validate against a JSON schema.")


    args=parser.parse_args()

    set_logging_level( int(args.verbosity) )

    for file_path in args.file_paths:
        json_path = Path( file_path )

        if sgf.get_format( json_path ) != sgf.SegFormat.JSON:
            logger.warning(f"{file_path} is not a valid JSON file: skipping.")
            continue

        segdict = None
        with open( json_path, 'r') as json_if:
            segdict = json.load( json_if )

            if args.diagnose:
                logger.info("File diagnosis")
                sgf.json_doctor( segdict, dry_run=True )
                continue

            if args.repair:
                logger.info("Repairing file")
                segdict = sgf.json_doctor( segdict )

            line_dicts = sgf.line_dicts_from_segmentation_dict( segdict )

            # delete unwanted features
#            if args.delete_line_features:
#                for line in line_dicts:
#                    for key in args.delete_line_features:
#                        if key not in line:
#                            continue
#                        del line[key]

            # remove transcriptions
            if args.drop_transcription:
                for line in line_dicts: 
                    if 'text' in line:
                        del line['text']

            # insert metadata at the top
            regions = segdict['regions']
            del segdict['regions']
            segdict['metadata'].update( {'created': str(datetime.now().isoformat('T','seconds')), 'creator': __file__ })

            if args.comment:
                segdict['metadata']['comments']=args.comment
            segdict['regions']=regions

            # output

        segdict_str = json.dumps( segdict, indent=2 )
        if not args.out:
            print( segdict_str )
            continue

        out_path = ''
        if args.out == 'auto':
            if not re.search( r'{}$'.format(args.input_suffix), Path(file_path).name):
                logger.warning(f"Input file path '{Path(file_path).name}' does not match input suffix '{args.input_suffix}': output aborted.")
                continue
            out_path = re.sub(r'{}$'.format( args.input_suffix ), args.output_suffix, file_path ) 
        logger.debug(f"Output file = {out_path}")

        if not args.overwrite_existing and Path(out_path).exists():
            logger.info("File {} exists: skipping.".format( out_path ))
            continue
        with open(out_path, 'w') as json_outf:
            logger.info(f"W: {Path(file_path).name} → {Path(out_path).name}")
            json_outf.write( segdict_str )
    return 0

