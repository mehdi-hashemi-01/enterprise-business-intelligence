"""Run the project root."""
from pathlib import Path
from runpy import run_path

folder = Path(__file__).resolve().parent
steps = ['business_insights', 'strategic_recommendations', 'plot_business_insights', 'validate_results']
for i, step in enumerate(steps, 1):
    print(f'[{i}/{len(steps)}] {step}', flush=True)
    run_path(str(folder / ('20_' + step + '.py')), run_name='__main__')
