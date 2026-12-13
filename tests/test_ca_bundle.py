"""The CA bundle ``requests`` verifies TLS against when called without ``verify=``.

No ``requests`` call in ``src/`` or ``scripts/`` passes ``verify=``, so each trusts
certifi's bundle, ``requests.utils.DEFAULT_CA_BUNDLE_PATH``, unless the environment
sets ``REQUESTS_CA_BUNDLE`` or ``CURL_CA_BUNDLE``. The offline tests stub the network
and never read that bundle.
"""

from pathlib import Path

import requests.utils

# The root whose eMudhra intermediates had their private keys compromised
# (GHSA-6q48-6c7w-9gw2). certifi 2026.10.18 removed it; certifi labels each root
# with a ``# Label: "<name>"`` comment line.
COMPROMISED_ROOT_LABEL = '# Label: "emSign ECC Root CA - G3"'


def ca_bundle() -> str:
    """The PEM text of the bundle ``requests`` verifies against by default."""
    return Path(requests.utils.DEFAULT_CA_BUNDLE_PATH).read_text()


def test_ca_bundle_holds_roots():
    assert ca_bundle().count("-----BEGIN CERTIFICATE-----") > 100


def test_ca_bundle_does_not_trust_compromised_emsign_root():
    trusted = COMPROMISED_ROOT_LABEL in ca_bundle()
    assert not trusted, f"{requests.utils.DEFAULT_CA_BUNDLE_PATH} still holds {COMPROMISED_ROOT_LABEL}"
