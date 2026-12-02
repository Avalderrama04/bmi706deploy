"""Download the WHO source files that build_who_data.py reads.

Fetches three CSVs from WHO's public immunization data API (WIISE, the data
behind immunizationdata.who.int) and saves them under the names the build
script expects:

  who_measles_incidence_rate.csv  <- MT_AD_INC_RATE_LONG, measles rows only
  who_measles_coverage_mcv.csv    <- MT_AD_COV_NATIONAL_LONG, WUENIC MCV1/MCV2 rows only
  who_countries_income.csv        <- REF_COUNTRIES (WHO region, income group,
                                     development status, Gavi eligibility)

Default destination: ../../data, i.e. the `data` folder next to the repository,
which is also where build_who_data.py looks. Uses only the standard library.

Usage: python3 download_who_data.py [--data-dir PATH]
"""
import argparse
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
API = 'https://xmart-api-public.who.int/WIISE/'
SOURCES = {
    'who_measles_incidence_rate.csv': ('MT_AD_INC_RATE_LONG', {
        '$filter': "DISEASE eq 'MEASLES'",
        '$select': 'GROUP,CODE,NAME,YEAR,DISEASE,INCIDENCE_RATE',
    }),
    'who_measles_coverage_mcv.csv': ('MT_AD_COV_NATIONAL_LONG', {
        '$filter': "COVERAGE_CATEGORY eq 'WUENIC' and (ANTIGEN eq 'MCV1' or ANTIGEN eq 'MCV2')",
        '$select': 'ISO_3_CODE,COUNTRYNAME,YEAR,COVERAGE_CATEGORY,ANTIGEN,COVERAGE',
    }),
    'who_countries_income.csv': ('REF_COUNTRIES', {
        '$select': 'CODE,NAMEWORKEN,WHOREGIONC,WBINCOMESTATUS,DEVELOPMENTSTATUS,GRP_GAVICTY',
    }),
}


def download(data_dir):
    data_dir.mkdir(parents=True, exist_ok=True)
    for filename, (view, query) in SOURCES.items():
        url = API + view + '?' + urllib.parse.urlencode({**query, '$format': 'csv'})
        request = urllib.request.Request(url, headers={'User-Agent': 'measles-observatory-data-script'})
        with urllib.request.urlopen(request, timeout=120) as response:
            body = response.read()
        rows = body.count(b'\n') - 1
        if rows < 1:
            raise SystemExit(f'{view} returned no rows; WHO may have renamed the view. URL: {url}')
        (data_dir / filename).write_bytes(body)
        print(f'Saved {filename}: {rows} rows from {view}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--data-dir', type=Path, default=ROOT.parent.parent / 'data')
    download(parser.parse_args().data_dir)
