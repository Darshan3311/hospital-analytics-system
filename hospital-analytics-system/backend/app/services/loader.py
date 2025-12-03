"""
CSV Loader service using pandas and SQLAlchemy for bulk inserts
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'mysql+mysqlconnector://root:password@localhost:3306/hospital_analytics')


def load_csvs(outdir='data_output'):
    # Make sure path is absolute
    outdir = os.path.abspath(outdir)
    
    files = {
        'hospitals': os.path.join(outdir, 'hospitals.csv'),
        'patients': os.path.join(outdir, 'patients.csv'),
        'diagnoses': os.path.join(outdir, 'diagnoses.csv'),
        'treatments': os.path.join(outdir, 'treatments.csv'),
        'billing': os.path.join(outdir, 'billing.csv'),
    }
    
    # Verify all files exist
    for table, fpath in files.items():
        if not os.path.exists(fpath):
            raise FileNotFoundError(f"CSV not found: {fpath}")
    
    # Create engine
    engine = create_engine(DATABASE_URL)
    
    try:
        with engine.connect() as conn:
            # Disable FK checks for loading
            conn.execute(text('SET foreign_key_checks = 0'))
            conn.commit()
            
            # Load each CSV file
            for table, fpath in files.items():
                print(f"Loading {fpath} into {table}...")
                df = pd.read_csv(fpath)
                
                # Use pandas to_sql with chunksize for better performance
                df.to_sql(
                    name=table,
                    con=engine,
                    if_exists='append',
                    index=False,
                    chunksize=1000,
                    method='multi'
                )
                print(f"  Loaded {len(df)} rows into {table}")
            
            # Re-enable FK checks
            conn.execute(text('SET foreign_key_checks = 1'))
            conn.commit()
            
        print("All data loaded successfully!")
    except Exception as e:
        print(f"Error loading data: {e}")
        raise
    finally:
        engine.dispose()


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--outdir', default='data_output')
    args = parser.parse_args()
    load_csvs(args.outdir)
