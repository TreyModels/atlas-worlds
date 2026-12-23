# Source the authors' original transitions with deterministic observation hooks.
args <- commandArgs(trailingOnly=TRUE)
if (length(args) != 6) stop('usage: run.R setting seed periods output observer[0/1] baseline|fiscal')
arm <- args[6]; stopifnot(arm %in% c('baseline','fiscal'))
setting <- args[1]; seed <- as.integer(args[2]); periods <- as.integer(args[3])
output <- normalizePath(args[4], mustWork=FALSE); observed <- as.integer(args[5]) == 1L
script <- sub('^--file=', '', grep('^--file=', commandArgs(), value=TRUE)[1])
root <- dirname(dirname(dirname(normalizePath(script))))
dir.create(output, recursive=TRUE, showWarnings=FALSE)
if (length(list.files(output,pattern='(\\.bin$|original-result\\.rds$|regional\\.csv$)')))
  stop('Output already contains simulation records; use a fresh directory')
env <- new.env(parent=globalenv())
env$setting <- setting
start <- parse(file=file.path(root,'source/archive/R/Start.R'))
# Evaluate the unchanged specification blocks and common model parameters only.
begun <- FALSE
for (ex in start) {
  text <- paste(deparse(ex),collapse=' ')
  if (startsWith(text, 'if (setting ==')) begun <- TRUE
  if (startsWith(text, 'plotcode =')) break
  if (begun) eval(ex, envir=env)
}
env$Tmax <- periods; env$roundI <- seed
env$mainfolder <- paste0(output, '/'); env$folder <- paste0(output,'/Output/')
dir.create(env$folder, showWarnings=FALSE)
# Preserve DBF numeric bits and R attribute types rather than round-trip through CSV.
prepared <- readRDS(file.path(root,'inputs/authors-inputs.rds'))
list2env(prepared,envir=env)
stopifnot(env$maxseadist==6)
env$drawmap <- 0L
env$mapfile <- '' # Drawing is disabled; no geometry is read by transitions.

source <- paste(readLines(file.path(root,'source/archive/R/Maincode.R')),collapse='\n')
patch <- function(old,new,expected=1L) {
  hits <- gregexpr(old,source,fixed=TRUE)[[1]]
  count <- if(hits[1]<0) 0L else length(hits)
  if(count!=expected) stop(paste('unexpected source occurrence count:',old,count))
  source <<- gsub(old,new,source,fixed=TRUE)
}

if (observed) {
  env$obs_next <- 0L
  env$obs_count <- 0L
  env$obs_alloc <- function(n) {
    if (!n) return(integer(0))
    ids <- seq.int(env$obs_next+1L,length.out=n)
    env$obs_next <- env$obs_next+n
    ids
  }
  env$obs_save <- function(territories,strict,largest,timer) {
    stopifnot(timer==env$obs_count)
    env$obs_count <- env$obs_count+1L
    stopifnot(length(territories)==length(strict),length(strict)==length(largest),
              !anyDuplicated(strict),!anyDuplicated(largest))
    owner <- integer(nrow(env$EAdta))
    sizes <- lengths(territories)
    cells <- unlist(territories,use.names=FALSE)
    stopifnot(length(cells)==length(owner),!anyDuplicated(cells))
    owner[cells] <- rep(seq_along(territories),sizes)
    for (region in c('China','Europe')) {
      idx <- which(env$EAdta[[region]]==1)
      for (mode in c('strict','largest')) {
        ids <- if(mode=='strict') strict else largest
        con <- file(file.path(output,paste0(region,'-',mode,'.bin')),open='ab')
        writeBin(as.integer(ids[owner[idx]]),con,size=4,endian='little');close(con)
      }
    }
  }
  patch('nationno=length(nation.territory)',
    paste0('nationno=length(nation.territory)\n',
      'if(timer == 0L) { obs_ids <- obs_alloc(nationno); obs_largest <- obs_ids }; ',
      'obs_save(nation.territory,obs_ids,obs_largest,timer)'),expected=2L)
  # timer is first defined below the initialization, so initialize it for that hook.
  env$timer <- 0L
  patch('nation.territory=nation.territory[-nationdied.fid]',
    paste0('nation.territory=nation.territory[-nationdied.fid]\n',
      'obs_ids <- obs_ids[-nationdied.fid]; obs_largest <- obs_largest[-nationdied.fid]'),2L)
  patch('nation.territory=c(nation.territory,as.vector(unlist(pixel.seperate)))',
    paste0('nation.territory=c(nation.territory,as.vector(unlist(pixel.seperate)))\n',
      'obs_new <- obs_alloc(length(unlist(pixel.seperate))); ',
      'obs_ids <- c(obs_ids,obs_new); obs_largest <- c(obs_largest,obs_new)'))
  patch('nation.territory=nation.territory[-splitid]',
    paste0('obs_split_largest <- integer(0); ',
      'for(obs_i in splitid) { obs_parts <- nation.split[[obs_i]]; ',
      'obs_child <- obs_alloc(length(obs_parts)); ',
      'obs_child[which.max(lengths(obs_parts))] <- obs_largest[obs_i]; ',
      'obs_split_largest <- c(obs_split_largest,obs_child) }; ',
      'obs_ids <- c(obs_ids[-splitid],obs_alloc(length(nation.split.territory))); ',
      'obs_largest <- c(obs_largest[-splitid],obs_split_largest);\n',
      'nation.territory=nation.territory[-splitid]'))
  stopifnot(env$shockprob_regime==0,env$shockprob_general==0,env$start_with_regime==0)
}
if (arm == 'fiscal') {
  source(file.path(root,'variants/fiscal/hooks.R'), local=TRUE)
  env$fiscal_recover <- fiscal_recover
  env$fiscal_reset <- fiscal_reset
  env$fiscal_receipts <- fiscal_receipts
  install_fiscal()
}
# A fresh explicit RNG stream replaces the archived driver's unspecified seed.
RNGkind('Mersenne-Twister','Inversion','Rejection'); set.seed(seed)
before <- proc.time()
result <- eval(parse(text=source),envir=env)
elapsed <- proc.time()-before
if (arm == 'fiscal') {
  saveRDS(list(authority=env$fiscal.authority, audit=env$fiscal.audit),
          file.path(output,'fiscal-state.rds'))
  audit <- do.call(rbind,env$fiscal.audit)
  write.csv(audit,file.path(output,'fiscal-audit.csv'),row.names=FALSE)
}
if(observed) stopifnot(env$obs_count==periods+1L)
saveRDS(list(result=result,territories=env$nation.territory,
             origin=env$nation.orgpixel,rng=.Random.seed),file.path(output,'original-result.rds'))
write.csv(data.frame(period=seq_len(periods),elapsed_year=5*seq_len(periods),
 HHI_China=result$Hihis.CN,HHI_Europe=result$Hihis.EU,
 largest_China_cells=result$regimesize.CN[1,],largest_Europe_cells=result$regimesize.EU[1,]),
 file.path(output,'regional.csv'),row.names=FALSE)
writeLines(capture.output(sessionInfo()),file.path(output,'session.txt'))
write.csv(data.frame(setting=setting,seed=seed,periods=periods,observer=observed,arm=arm,
                    elapsed_seconds=unname(elapsed['elapsed'])),
          file.path(output,'run.csv'),row.names=FALSE)
