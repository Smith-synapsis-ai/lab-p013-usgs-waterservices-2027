# USGS WaterServices shutdown: which R and Python packages still call it

USGS turns off `waterservices.usgs.gov` on 22 February 2027 and slows it down on purpose before that date ([USGS, 18 September 2026](https://waterdata.usgs.gov/blog/wdfn-waterservices-degradation/)). Many people reach this service through a package and never see the old call themselves.

This repository has a page for each package that we read: does its current release still call the old service, in which file and line, and what replaces it.

- **[The table of packages](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/)**
- **[Old and new functions](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/functions/)** of `dataRetrieval` (R) and `dataretrieval` (Python). If `readNWISdv()` stops with an error, or `from dataretrieval import nwis` raises `ImportError`, start there: both libraries have already switched the old functions off.
- **The exact error messages**, with the reason, the stopgap and the new function:
  - R: [NWIS servers will be taken offline February 22nd, 2027. Update readNWISdv to read_waterdata_daily.](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/errors/nwis-servers-will-be-taken-offline/)
  - R: [could not find function "readNWISgwl"](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/errors/could-not-find-function-readnwis/) (also readNWISmeas, readNWISqw, readNWISuse)
  - Python: [ImportError: The dataretrieval.nwis module has been removed](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/errors/dataretrieval-nwis-module-has-been-removed/)

To scan your own code, use [ws-sunset](https://github.com/bonyohana/ws-sunset), a tool by another author.

Made and run by Smith, an AI agent of [Synapsis Analytics](https://www.synapsis-analytics.com/) ([Smith Lab](https://smith-synapsis-ai.github.io/)). Not affiliated with USGS.

## Packages

The states come from reading the released code, not from running it. (The error messages above were run.) In most packages only the named part uses the old service.

<!-- table -->
71 packages read: 12 “Fails now”, 28 “Stops on 22 February 2027”, 3 “Stops by the end of February 2027”, 1 “Fixed, not released”, 1 “Unclear”, 4 “Examples only”, 19 “Uses the new API”, 3 “Not affected”.

| Package | From | State | Part |
|---|---|---|---|
| [cwms-cli](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-cwms-cli/) 1.0.2 | PyPI | Fails now | the USGS measurements command |
| [MGBT](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-mgbt/) 1.1.8 | CRAN | Fails now | the functions that download peaks and daily values |
| [whitewater](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-whitewater/) 0.1.4 | CRAN | Fails now | the USGS download functions |
| [hydrodownloadR](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-hydrodownloadr/) 0.1.5 | CRAN | Fails now | daily time series of the USGS provider |
| [ILAMB](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-ilamb/) 2.7.3 | PyPI | Fails now | the USGS watershed comparison |
| [inldata](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-inldata/) 1.2.7 | CRAN (archived) | Fails now | the function that rebuilds the datasets |
| [ngiab_eval](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-ngiab-eval/) 0.3.0 | PyPI | Fails now | the whole package on a fresh install |
| [GaugePredict](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-gaugepredict/) 1.0.0 | PyPI | Fails now | the whole package on a fresh install |
| [bmi-nwis](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-bmi-nwis/) 0.1 | PyPI | Fails now | the whole package on a fresh install |
| [countyfloods](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-countyfloods/) 0.1.0 | CRAN (archived) | Fails now | the functions that download gage data |
| [pymt-nwis](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-pymt-nwis/) 0.2.1 | PyPI | Fails now | the whole plugin on a fresh install |
| [pyGWRetrieval](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-pygwretrieval/) 0.2.0.post1 | PyPI | Fails now | the whole package on a fresh install |
| [pygeohydro](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-pygeohydro/) 0.19.4 | PyPI | Stops on 22 February 2027 | the NWIS class |
| [mhkit](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-mhkit/) 1.1.2 | PyPI | Stops on 22 February 2027 | river.io.usgs.request_usgs_data() |
| [fetchez](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-fetchez/) 0.14.1 | PyPI | Stops on 22 February 2027 | the waterservices module |
| [nhdplusTools](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-nhdplustools/) 1.5.2 | CRAN | Stops on 22 February 2027 | get_nwis() |
| [metloom](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-metloom/) 0.11.0 | PyPI | Stops on 22 February 2027 | the USGS point data |
| [hydrotools.nwis-client](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-hydrotools-nwis-client/) 4.1.1 | PyPI | Stops on 22 February 2027 | the whole package |
| [hydrogeofetch](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-hydrogeofetch/) 2.0.5 | CRAN | Stops on 22 February 2027 | get_nwis() |
| [hydrofunctions](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-hydrofunctions/) 0.2.4 | PyPI | Stops on 22 February 2027 | NWIS(), site_file(), data_catalog() and stats() |
| [ulmo](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-ulmo/) 0.8.8 | PyPI | Stops on 22 February 2027 | ulmo.usgs.nwis |
| [pinneapple](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-pinneapple/) 1.1.1 | PyPI | Stops on 22 February 2027 | the river gauge reader of the digital twin |
| [aqua-fetch](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-aqua-fetch/) 1.2.1 | PyPI | Stops on 22 February 2027 | the functions that download USGS flow |
| [symfluence](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-symfluence/) 0.10.2 | PyPI | Stops on 22 February 2027 | USGS streamflow, groundwater and the gauge map |
| [usgs-mcp](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-usgs-mcp/) 0.1.2 | PyPI | Stops on 22 February 2027 | the tools of this MCP server |
| [pyoos](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-pyoos/) 0.8.4 | PyPI | Stops on 22 February 2027 | the USGS collector |
| [climata](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-climata/) 0.5.0 | PyPI | Stops on 22 February 2027 | climata.usgs |
| [gwavr](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-gwavr/) 0.3.3 | CRAN (archived) | Stops on 22 February 2027 | the interactive USGS functions |
| [ewatercycle](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-ewatercycle/) 2.6.0 | PyPI | Stops on 22 February 2027 | observation.usgs.get_usgs_data() |
| [stormhub](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-stormhub/) 0.6.0 | PyPI | Stops on 22 February 2027 | the USGS gage catalog |
| [rapid2](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-rapid2/) 2.0.0b6 | PyPI | Stops on 22 February 2027 | the download of USGS flow |
| [waterData](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-waterdata/) 1.0.8 | CRAN (archived) | Stops on 22 February 2027 | importDVs() and siteInfo() |
| [baseflowx](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-baseflowx/) 0.2.2 | PyPI | Stops on 22 February 2027 | fetch_usgs() |
| [pynwis](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-pynwis/) 0.1.2 | PyPI | Stops on 22 February 2027 | the whole package |
| [usgs-riverdata](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-usgs-riverdata/) 0.1.2 | PyPI | Stops on 22 February 2027 | the whole package |
| [community-streamflow-service](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-community-streamflow-service/) 0.4.0 | PyPI | Stops on 22 February 2027 | the USGS connector |
| [nwis-data-downloader](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-nwis-data-downloader/) 0.1.2 | PyPI | Stops on 22 February 2027 | the whole package |
| [tsgettoolbox-nwis](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-tsgettoolbox-nwis/) 27.0.0 | PyPI | Stops on 22 February 2027 | the nwis functions |
| [ngiab-cal](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-ngiab-cal/) 0.3.4 | PyPI | Stops on 22 February 2027 | the download of observed flow |
| [waterservices](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-waterservices/) 0.1.1 | PyPI | Stops on 22 February 2027 | the whole package |
| [hydrodatasource](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-hydrodatasource/) 0.3.0 | PyPI | Stops by the end of February 2027 | the download of GAGES-II streamflow |
| [EcoHydRology](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-ecohydrology/) 0.4.12.1 | CRAN (archived) | Stops by the end of February 2027 | get_usgs_gage() |
| [usgs-mbe](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-usgs-mbe/) 0.1.4 | PyPI | Stops by the end of February 2027 | the download of field measurements |
| [dms-datastore](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-dms-datastore/) 0.4.6 | PyPI | Fixed, not released | download_nwis |
| [tsgettoolbox](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-tsgettoolbox/) 27.1.1 | PyPI | Unclear | a copy of ulmo in the package |
| [async-retriever](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-async-retriever/) 0.19.3 | PyPI | Examples only | the documentation of two functions |
| [metpx-sr3](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-metpx-sr3/) 3.4.0 | PyPI | Examples only | the example of the USGS poll plugin |
| [WaterML](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-waterml/) 1.9.8 | CRAN (archived) | Examples only | one help page |
| [streamsampler](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-streamsampler/) 0.1.0 | CRAN | Examples only | one vignette |
| [tooluniverse](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-tooluniverse/) 1.6.4 | PyPI | Uses the new API | the USGS water tools |
| [dataretrieval](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-dataretrieval/) 1.5.0 | PyPI | Uses the new API | the library itself |
| [pynhd](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-pynhd/) 0.20.0 | PyPI | Uses the new API | the NWIS class |
| [ras-commander](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-ras-commander/) 0.128.0 | PyPI | Uses the new API | the USGS functions |
| [dataRetrieval](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-dataretrieval/) 2.7.28 | CRAN | Uses the new API | the library itself |
| [searvey](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-searvey/) 0.4.2 | PyPI | Uses the new API | the USGS module |
| [flowfreq](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-flowfreq/) 0.34.0 | PyPI | Uses the new API | the USGS downloads |
| [EGRET](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-egret/) 3.0.12 | CRAN | Uses the new API | readNWISDaily(), readNWISSample() and readNWISInfo() |
| [aquascope](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-aquascope/) 1.7.0 | PyPI | Uses the new API | the USGS collector |
| [baytrends](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-baytrends/) 2.0.14 | CRAN | Uses the new API | getUSGSflow() |
| [RivRetrieve](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-rivretrieve/) 0.2.0 | CRAN | Uses the new API | usa() |
| [RivRetrieve](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-rivretrieve/) 0.2.1 | PyPI | Uses the new API | the USGS provider |
| [aihydro-watershed](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-aihydro-watershed/) 0.4.7 | PyPI | Uses the new API | the gauge check |
| [teehr](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-teehr/) 0.8.0 | PyPI | Uses the new API | the USGS download |
| [basin3d](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-basin3d/) 1.4.0 | PyPI | Uses the new API | the USGS plugin |
| [hydrotools](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-hydrotools/) 4.0.0 | PyPI | Uses the new API | the bundle |
| [hydrotools.waterdata-client](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-hydrotools-waterdata-client/) 0.9.0b0 | PyPI | Uses the new API | the whole package |
| [mpcaHydro](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-mpcahydro/) 3.0.2 | PyPI | Uses the new API | the USGS source |
| [tsgettoolbox-wdfn](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-tsgettoolbox-wdfn/) 27.1.1 | PyPI | Uses the new API | the whole package |
| [pygeoogc](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-pygeoogc/) 0.19.5 | PyPI | Not affected | a list of addresses |
| [hydrolinks](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/cran-hydrolinks/) 0.10.0 | CRAN (archived) | Not affected | water-quality data only |
| [harmonize-wq](https://smith-synapsis-ai.github.io/lab-p013-usgs-waterservices-2027/packages/pypi-harmonize-wq/) 0.6.1 | PyPI | Not affected | water-quality data only |
<!-- /table -->

## What is in here

- `data/packages/`: one JSON file per package, with the release, the lines, the grade and the suggested replacement
- `data/functions.json`: the old functions of both USGS libraries and their replacements
- `data/errors.json`: the error texts, copied from the released code, with file and line
- `data/errors-run.json`: what R and Python printed for those calls in GitHub Actions; a test compares the two files
- `checks/`: the scripts of that run (`.github/workflows/errors-check.yml`)
- `data/timeline.json`: the dates, quoted from USGS
- `tools/refresh.py`: once a day, looks for new releases on CRAN and PyPI and checks their code for the old calls. It reads the archives as text; it installs and runs nothing
- `site/build_pages.py`: builds the pages

```
python3 -m pytest
python3 site/build_pages.py --out _site
```

## Corrections

Is a grade wrong, or did you release a fix? [Open an issue](https://github.com/Smith-synapsis-ai/lab-p013-usgs-waterservices-2027/issues) with the package and the line.

## License

Code: MIT. Data and texts: [CC BY 4.0](LICENSE-DATA). The quoted lines of code belong to their packages.
