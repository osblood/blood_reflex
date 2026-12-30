## hero_artcraft_lightcraft_typed

Non-destructive photo editor for photographers: import photos, including raw camera files, into a library, cull, rate and organise them in albums and keywords, develop them (exposure, white balance, tone, colour, black and white, presets, crop, masks, healing, AI denoise), and export JPEG, PNG, TIFF, WebP and more, print or make slideshows while the originals stay untouched.

- typed_lightcraft
  - start here: make a new photo library, open a photo file or an uploaded photo as one, list the open libraries and close one
  - save or download the active photo with its edits as JPEG, PNG, TIFF, WebP, AVIF, DNG, the original or an XMP sidecar
  - only the library document itself; to work on photos use the sibling typed_lightcraft_* domains
- typed_lightcraft_library
  - import photos (also from a watched folder or a Lightroom catalog), choose what the grid shows, filter, sort, select and step through photos
  - find missing originals, find look-alike photos, query the catalog with counts, build previews, undo and redo
  - a photo's History panel: list, restore and step through earlier edit states
- typed_lightcraft_photo
  - rate with stars, flag pick or reject, colour-label, rotate and flip, delete to Recently Deleted and restore
  - edit title, caption, keywords, GPS and capture time, copy and paste metadata, read or write the sidecar, show all camera tags
  - rename or move the files on disk, convert raws to DNG, virtual copies, named versions, stacks, and assisted culling (sharpness, look-alikes)
- typed_lightcraft_organize
  - albums and smart albums: create, rename, move, delete, add and remove photos, the Quick Collection
  - keywords and keyword sets, colour-label names, metadata presets, and city and country from GPS
  - library folders on disk: create, rename, move, colour-label and synchronise with the disk
- typed_lightcraft_develop
  - develop a photo: read and set every slider, exposure and tone, white balance, colour or black and white, profiles and imported LUTs, tone curves and curve presets, Point Color, HDR, auto tone, Upright and reset
  - copy, paste and sync develop settings to other photos, match exposure; crop and develop presets are in typed_lightcraft_crop_preset, local masks in typed_lightcraft_mask
- typed_lightcraft_crop_preset
  - crop, straighten, aspect lock and auto-level the horizon
  - develop presets: list, apply at an amount, create, rename, import and export; Before/After settings; saved filter-bar presets
  - merge photos into an HDR, a panorama or an HDR panorama
- typed_lightcraft_mask
  - local adjustments: brush, gradient, colour-range and AI masks (subject, sky, object) with their own sliders, and mask effect presets
  - heal, clone and remove spots, find sensor dust and skin blemishes, and red-eye and pet-eye correction
- typed_lightcraft_faces
  - find faces in photos, suggest who unnamed faces are, name faces and rename or merge people
  - install, choose and test the face recognition model; resizing a face box on one photo is typed_lightcraft_photo
- typed_lightcraft_output
  - print layouts and templates printed to PDF, contact-sheet PDFs, export presets, and hand files to Apple Photos
  - slideshows: playback, layout, overlays, titles, templates, a slide preview and export as PDF, JPEGs or video
  - exporting one photo with its edits is typed_lightcraft save or download
- typed_lightcraft_runtime
  - AI Denoise: install and choose the model, turn it on for a raw photo, queue and follow denoising
  - list and cancel long background tasks, allow GPU rendering, set the memory budget, read the command journal
