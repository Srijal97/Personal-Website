# srijalshekhar.com

The personal website of Srijal Shekhar Poojari, in the "Field Notebook" design. It is a small
[Jekyll](https://jekyllrb.com/) site with no theme gem: the layouts, styles and scripts are all in this repository.
Netlify builds and publishes it every time the `master` branch is pushed.

## How the site is organised

| Path | What it is |
|---|---|
| `index.html` | The home page: the introduction, the featured projects, Earlier entries, Publications and Contact. |
| `_projects/*.md` | One Markdown file per project, served at `/projects/<file name>/`. |
| `projects/index.html` | `/projects/`: every project, newest first. |
| `publications/index.html` | `/publications/`: the publication list. |
| `404.html` | The page Netlify shows for a missing address. |
| `_bibliography/papers.bib` | The publications, read by [jekyll-scholar](https://github.com/inukshuk/jekyll-scholar). |
| `_data/projects.yml` | Optional extras per project: date range, the home page's shorter title and line, thumbnail focus. |
| `_data/images.yml` | Pixel sizes of the images, written by `tools/make_images.py`. Do not edit by hand. |
| `_layouts/` | `default.html` (every page), `page.html` (a project page), `bib.html` (one publication). |
| `_includes/` | The page head, masthead, footer, figures, project lists and the publication list. |
| `assets/css/site.css` | All styles, including the light and dark themes. |
| `assets/js/site.js` | The Auto / Light / Dark switch in the footer. |
| `assets/img/` | Photos at full size. `web/` and `thumb/` hold the smaller copies the pages use. |
| `assets/pdf/` | The CV and other PDFs. |
| `tools/make_images.py` | Makes the smaller image copies (see below). Not part of the built site. |
| `_config.yml` | Site settings: name, tagline, email, CV link, profile links, publication settings. |
| `netlify.toml` | Netlify's build command and the redirects for old addresses. |

## Adding a project

1. Create `_projects/<year>_<name>.md`. The file name sets the address (`/projects/<year>_<name>/`), and its first four
   characters are the year shown for it on its page and in the lists (step 4 can give a date range instead). Start it with:

   ```yaml
   ---
   layout: page
   title: Project title
   description: One sentence shown under the title and in the project lists.
   img: assets/img/<year>_<name>_photo.jpg
   ---
   ```

   `img` is the list thumbnail and the picture shown when the page is shared.
2. Write the text in Markdown. Photos go in rows, each followed by an optional caption:

   ```html
   <div class="row">
       <div class="col-sm mt-3 mt-md-0">
           {% include figure.html path="assets/img/photo.jpg" title="What the photo shows" class="img-fluid rounded z-depth-1" %}
       </div>
   </div>
   <div class="caption">
       The caption.
   </div>
   ```

   Two or three `col-sm` columns put photos side by side (`col-sm-4` with `col-sm-8` and so on set uneven widths).
   YouTube videos can be pasted as YouTube's embed code (`<iframe ...>`).
3. Put the photos in `assets/img/` and run `python -I tools/make_images.py`.
4. Optional: add the project to `_data/projects.yml` to give it a date range such as `"2021–2023"`, shown on its page and
   in the lists (which are sorted by the last year), or a focus point for its square thumbnail.
5. The home page lists every project under Earlier entries, except the ones named in `featured:` at the top of
   `index.html`, which get a full entry written in `index.html` itself.

## Adding a publication

Add its BibTeX entry to `_bibliography/papers.bib`, keeping the file newest first; the site shows the entries in the
order of the file. Write the venue in full, in the same pattern as the other entries:

- conference paper (`@inproceedings`): `booktitle={IEEE International Conference on Robotics and Automation (ICRA 2026)}`
  and `address={Vienna, Austria}`
- journal article (`@article`): `journal={IEEE Transactions on Intelligent Vehicles}`
- thesis (`@mastersthesis`, `@phdthesis`): `school={University of Maryland, College Park}`
- submitted paper (`@unpublished`): `note={Under review, IEEE International Conference on Robotics and Automation (ICRA 2027)}`

Add `doi={...}` for the DOI link. Author names are shown as initials and surname, with the names listed under
`scholar:` in `_config.yml` in bold.

## Images

The originals in `assets/img/` can be several megabytes and keep their addresses. The pages use smaller copies:

- `assets/img/web/<name>`: longest side at most 1600 px, for photos on the pages (a PNG photo or screenshot without
  transparency that would be over 300 KB gets a JPEG copy instead, `web/<name>.jpg`, which `_data/images.yml` names);
- `assets/img/thumb/<name>`: shortest side at most 200 px, for the list thumbnails.

After adding or replacing a photo, run (Python 3 with Pillow, `python -m pip install Pillow`):

```sh
python -I tools/make_images.py          # new or changed images only
python -I tools/make_images.py --force  # remake every copy
```

It makes copies only of images the site mentions, rotates them upright, converts them to sRGB, removes metadata, and
writes their sizes to `_data/images.yml`. A photo without a copy still works: the page falls back to the original.

## Building locally

Ruby is not needed on the computer; Docker is. From the repository folder:

```sh
docker run --rm -v "$PWD:/srv/site" -v jekyllgems:/usr/local/bundle -w /srv/site ruby:3.3 \
  bash -lc "bundle install && JEKYLL_ENV=production bundle exec jekyll build"
```

(In Git Bash on Windows, put `MSYS_NO_PATHCONV=1` in front and use the full path, e.g. `-v "C:/path/to/Personal-Website:/srv/site"`.)
The `jekyllgems` volume keeps the downloaded gems between runs. The site is written to `_site/`; to look at it, serve
that folder, for example with `python -m http.server 8000 --directory _site`, and open http://localhost:8000/.

## Publishing

Netlify builds the `master` branch with the settings in `netlify.toml` (`bundle exec jekyll build`, publishing
`_site`), which override the Netlify dashboard. There is no `Gemfile.lock`, so each build uses the newest gem versions
the `Gemfile` allows. If a build fails, Netlify keeps the previous version online. `netlify.toml` also redirects the
old addresses `/cv/` (to the CV PDF), `/blog/` and `/news/` (to the home page).
