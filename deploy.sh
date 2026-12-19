#!/bin/bash
# Build cabaladada.org from scratch and publish it to Netlify.
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/opt/ruby/bin:$PATH"

bundle exec jekyll clean
JEKYLL_ENV=production bundle exec jekyll build
netlify deploy --prod --no-build --dir=_site --site 0208db20-8f3c-43dc-940c-e421a362eef7
