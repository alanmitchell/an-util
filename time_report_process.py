'''
Function to generate work summary for a project.
'''

import os
import math
import pandas as pd
from dateutil.parser import parse
import questionary

def print_divider (fh, div_len):
    print('<p>%s</p>' % ('_' * div_len), file=fh)

def make_report(project, proj_desc, start_date, end_date, hour_multiplier, notes):
    """Reads the timesheet tab-delimited file from the ~/Downloads directory, and
    writes the HTML project summary, time_report.html, file to the ~/Downloads directory.

    project: project code string
    projec_desc: project description
    start_date: starting date to include, any format parseable by dateutil
    end_date: ending date to include, any format parseable by dateutil

    Returns the full path to the output file.
    """

    # convert start_date and end_date into YYYYMMDD format
    start_date = parse(start_date).strftime('%Y%m%d')
    end_date = parse(end_date).strftime('%Y%m%d')

    # Determine the Downloads directory
    if os.path.exists('/mnt/c'):
        # on my Windows machine
        down_dir = '/mnt/c/Users/tabb9/Downloads'
    else:
        down_dir = os.path.expanduser('~/Downloads')

    # Read latest timesheet file into Dataframe
    ts_file_url = 'https://docs.google.com/spreadsheets/d/1ChHQ47LFvT_8jOmUfEOXm0l0x6ZlevQV2TVsEV6jo3c/export?format=tsv'
    df = pd.read_csv(ts_file_url, sep='\t')
    df["Date"] = pd.to_datetime(df["Date"], errors="raise", format="%m/%d/%Y")
    df = df.query('Hours > 0.0').copy()    # only Look at records with hours.
    # make a formatted date string
    df['Date_fmt'] =  [d.strftime('%Y%m%d') for d in df.Date]

    # File to write report to
    out_file = os.path.join(down_dir, 'time_report.html')

    # narrow the DataFrame to that project and dates
    df_proj = df.query('Project==@project and Date_fmt>=@start_date and Date_fmt<=@end_date').copy()

    # Ask whether only certain Tasks should be included, if there is more than one Task.
    tasks = df_proj.Task.unique()
    selected_tasks = list(tasks)
    # remove a NaN from the list (no Task listed). Trick: NaN doesn't equal itself.
    selected_tasks = [t for t in selected_tasks if t == t]
    if len(selected_tasks) > 1:
        choices = [questionary.Choice(str(task), checked=True) for task in tasks]
        selected_tasks = questionary.checkbox(
            "Select Tasks to include:", choices).ask()
        df_proj = df_proj.query("Task in @selected_tasks").copy()

    # Add a long date column
    df_proj['Date_long'] = [d.strftime('%A, %B %d, %Y') for d in df_proj.Date]

    # create summary of hours by day and total hours
    summary = {}
    
    for ix, row in df_proj.iterrows():
        rec = summary.get(row.Date_fmt, ('', 0.0, ''))
        task = row.Task
        # determine if an hour multiplier is applied
        if (project, task) in hour_multiplier:
            mult = hour_multiplier[(project, task)]
        elif (project, None) in hour_multiplier:
            mult = hour_multiplier[(project, None)]
        else:
            mult = 1.0
        hrs = round(row.Hours * mult, 2)
        desc = str(row.Description) if row.Description == row.Description else ''
        rec = (row.Date_long, rec[1] + hrs, rec[2] + ' ' + desc)
        summary[row.Date_fmt] = rec

    # create HTML report
    fout = open(out_file, 'w')

    header = open('time-template.html').read().replace('{proj_title}', proj_desc)
    print(header, file=fout)

    print('<p class="heading"><b>Billing Period Start: </b>%s-%s-%s<br>' % (start_date[:4], start_date[4:6], start_date[6:8]), file=fout)
    print('<b>Billing Period End: </b>&nbsp;%s-%s-%s</p>' % (end_date[:4], end_date[4:6], end_date[6:8]), file=fout)
    if len(selected_tasks) > 0:
        print(f'<p>Tasks Included: {", ".join(selected_tasks)}</p>', file=fout)
    print_divider(fout, 25)

    dates = sorted(summary)

    total_hrs = 0.0

    for dt in dates:
        rounded_up_hrs = math.ceil(summary[dt][1] / 0.25) * 0.25
        total_hrs += rounded_up_hrs
        print('<p class="heading"><b>%s:</b>&nbsp;&nbsp;%.2f hours<br><span class="text">%s</span></p>' % (summary[dt][0], rounded_up_hrs, summary[dt][2].strip()), file=fout)
    print_divider(fout, 25)
    print('<p class="heading"><b>TOTAL HOURS:</b>&nbsp;&nbsp;%.2f hours</p>' % total_hrs, file=fout)
    if project in notes:
        print(f'<p><i>{notes[project]}</i></p>', file=fout)
    print('</body></html>', file=fout)
    fout.close()

    print('Total Hours: %.2f' % total_hrs)

    return out_file

