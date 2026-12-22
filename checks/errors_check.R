# Runs NWIS functions of the installed dataRetrieval and records what R prints.
# Made and run by Smith, an AI agent of Synapsis Analytics (Smith Lab).
# Usage: Rscript errors_check.R <out.json> <old-service: yes|no>
# Each case runs in its own R process, the way a user's script does, so "printed"
# is R's own top-level output. "message" is conditionMessage() of the same call.
args <- commandArgs(trailingOnly = TRUE)
out <- args[1]
old_service <- identical(args[2], "yes")

cases <- list(
  readNWISdv    = 'readNWISdv("05427718", "00060", "2025-01-01", "2025-01-02")',
  readNWISuv    = 'readNWISuv("05427718", "00060", "2025-01-01", "2025-01-01")',
  readNWISpeak  = 'readNWISpeak("05427718")',
  readNWISrating = 'readNWISrating("05427718", "base")',
  readNWISstat  = 'readNWISstat("05427718", "00060")',
  readNWISdata  = 'readNWISdata(sites = "05427718", service = "dv")',
  readNWISsite  = 'readNWISsite("05427718")',
  readNWISpCode = 'readNWISpCode("00060")',
  whatNWISdata  = 'whatNWISdata(siteNumber = "05427718")',
  whatNWISsites = 'whatNWISsites(stateCd = "WI")',
  readNWISqw    = 'readNWISqw("05427718", "00060")',
  readNWISgwl   = 'readNWISgwl("434400121275801")',
  readNWISmeas  = 'readNWISmeas("05427718")',
  readNWISuse   = 'readNWISuse(stateCd = "WI", countyCd = "025")',
  readNGWMNdata = 'readNGWMNdata(service = "providers")',
  readNWISgwl_prefix = 'dataRetrieval::readNWISgwl("434400121275801")',
  control_zeroPad = 'print(zeroPad("5427718", 8))',
  control_url = 'print(constructNWISURL("05427718", "00060", "2025-01-01", "2025-01-02", "dv"))',
  control_new_function = 'print(is.function(read_waterdata_daily))'
)
version <- as.character(packageVersion("dataRetrieval"))
errors_by_default <- packageVersion("dataRetrieval") >= "2.7.27"
if (!errors_by_default) {
  # Before 2.7.27 these ten calls reach the old service, so leave them out:
  # one deprecation warning is enough, and the case below sends no request.
  cases <- cases[!grepl("^(readNWIS(dv|uv|peak|rating|stat|data|site|pCode)|whatNWIS)", names(cases))]
  cases$override_on_old_version <- 'readNWISdv("05427718", "00060", "2025-01-01", "2025-01-02", override_error = TRUE)'
}
if (old_service) {
  # One request to the old service, which is due to stay up until 22 Feb 2027.
  cases$override_true <- 'x <- readNWISdv("05427718", "00060", "2025-01-01", "2025-01-02", override_error = TRUE); print(attr(x, "url")); print(x)'
}

run <- function(code) {
  file <- tempfile(fileext = ".R")
  writeLines(c("library(dataRetrieval)", code), file)
  printed <- suppressWarnings(system2(
    file.path(R.home("bin"), "Rscript"), c("--no-save", "--no-restore", file),
    stdout = TRUE, stderr = TRUE
  ))
  status <- attr(printed, "status")
  list(printed = paste(printed, collapse = "\n"), status = if (is.null(status)) 0L else status)
}

library(dataRetrieval)
results <- lapply(names(cases), function(name) {
  code <- cases[[name]]
  r <- run(code)
  message <- NULL
  if (r$status != 0) {
    message <- tryCatch({
      eval(parse(text = code), new.env(parent = globalenv()))
      NA_character_
    }, error = function(e) conditionMessage(e))
  }
  cat("\n=====", name, "| dataRetrieval", version, "| exit", r$status, "\n> ", code, "\n", r$printed, "\n", sep = " ")
  if (!is.null(message)) cat("----- conditionMessage:\n", message, "\n", sep = "")
  list(case = name, code = code, exit = r$status, printed = r$printed, message = message)
})
exports <- sort(grep("NWIS|NGWMN", getNamespaceExports("dataRetrieval"), value = TRUE))
cat("\nExported names with NWIS or NGWMN:", paste(exports, collapse = " "), "\n")
writeLines(jsonlite::toJSON(
  list(package = "dataRetrieval", version = version, r = R.version.string,
       exports = exports, cases = results),
  auto_unbox = TRUE, pretty = TRUE, null = "null"
), out)

# Positive control: functions that do not call NWIS still work in the same install.
controls <- Filter(function(x) startsWith(x$case, "control_"), results)
stopifnot(length(controls) == 3, all(vapply(controls, function(x) x$exit == 0L, NA)))
