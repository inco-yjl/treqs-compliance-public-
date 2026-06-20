from email.policy import default
from treqs_compliance.check_compliance import check_compliance
import logging
import click
import os
import sys
from pathlib import Path


@click.group()
def treqs():
   #initialise logger
   logger = logging.getLogger('treqs-on-git.treqs-ng')
   #We use level 10 for debug, level 20 for verbose, level 30 and higher for important
   #This corresponds to the macros 10 for DEBUG, 20 for INFO, and 30 for WARNING, but has different semantics
   logger.setLevel(10)
   console_handler = logging.StreamHandler()
   #NOTE: We could have different levels for different handlers as well.
   # console_handler.setLevel(10)
   #only display message for now.
   formatter = logging.Formatter('%(message)s')
   console_handler.setFormatter(formatter)
   logger.addHandler(console_handler)
   pass


@click.command(help='Check compliance against a standard.')
@click.option('--recursive', type=bool, default=True ,help='Compliance checks on treqs elements recursively in all subfolders.')
@click.option('--ttim', default='./ttim.yaml', help='Path to a BOMI type and traceability information model (TTIM).')
@click.option('--standards', default='./compliance/standards.yaml', help='Path to available standards defined in Treqs')
@click.option('--verbose/--no-verbose', type=bool, default=False ,help='Print verbose output instead of only the most important messages.', show_default=True)
def compliance(recursive,ttim,standards,verbose):
    setVerbosity(verbose)
    cc = check_compliance()
    click.echo(cc.check_compliance(recursive,ttim,standards,verbose))



treqs.add_command(compliance)

def setVerbosity(verbose):
   if verbose:
      logging.getLogger('treqs-on-git.treqs-ng').setLevel(10)
   else:
      logging.getLogger('treqs-on-git.treqs-ng').setLevel(20)

if __name__ == '__main__':
    logging.basicConfig(stream=sys.stdout, format='%(message)s')
    treqs()
