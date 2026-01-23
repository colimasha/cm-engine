"""Click CLI framework for CM-Engine"""

import click
import logging
from pathlib import Path
from cm_engine.cli.commands import recon, scan, correlate

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


@click.group()
@click.option(
    "--config",
    type=click.Path(exists=False),
    help="Path to config file",
)
@click.option("--verbose", is_flag=True, help="Enable verbose logging")
def main(config, verbose):
    """
    CM-ENGINE: Hybrid OSINT & Vulnerability Scanner
    
    Integrates and correlates existing open-source tools for security research.
    """
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    if config:
        # Config handling will be done in commands
        pass


# Add command groups
main.add_command(recon.recon)
main.add_command(scan.scan)
main.add_command(correlate.correlate)


if __name__ == "__main__":
    main()
