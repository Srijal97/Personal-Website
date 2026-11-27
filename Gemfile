source "https://rubygems.org"

# Netlify runs `bundle install` and then `bundle exec jekyll build` (see netlify.toml).
gem "jekyll", "~> 4.3"
gem "webrick" # for `jekyll serve` on Ruby 3

group :jekyll_plugins do
  gem "jekyll-scholar" # publications from _bibliography/papers.bib
  gem "jekyll-sitemap" # sitemap.xml
end
