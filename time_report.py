#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#   "questionary",
#   "pandas",
# ]
# ///
"""Creates HTML and PDF versions of time report for a project.
"""

import os
import sys
from subprocess import run
from datetime import date, timedelta
from questionary import select, text
from time_report_process import make_report
from project_list import proj_map, hour_multiplier, notes

# Output directory for the PDF file.
if os.path.exists('/mnt/c'):
    # on my Windows machine
    pdf_out_dir = '/mnt/c/Users/tabb9/gdrive/Admin/Invoices/ToBill'
else:
    # On Chromebook
    pdf_out_dir = os.path.expanduser('~/gdrive/Admin/Invoices/ToBill')

project = select(
    'Select Project:',
    choices = list(proj_map.keys()),
).ask()

if project.strip() not in proj_map:
    print(f'{project} is not in the Project List.  Add to an-util/project-list.')
    sys.exit()
proj_desc = proj_map[project.strip()]

# make default start and end date from prior month
end_d = date.today().replace(day=1) - timedelta(days=1)
start_d = end_d.replace(day=1)
start_date = text('Enter Start Date, any format:', default=start_d.strftime('%b %e, %Y')).ask()
end_date = text('Enter End Date, any format:', default=end_d.strftime('%b %e, %Y')).ask()
pdf_fn = text('Enter PDF file name w/o .pdf:', default='detail').ask()

html_fn = make_report(project, proj_desc, start_date, end_date, hour_multiplier, notes)
pdf_out_fn = os.path.join(pdf_out_dir, pdf_fn + '.pdf')
run(['pandoc %s -s -o %s' % (html_fn, pdf_out_fn)], shell=True)

