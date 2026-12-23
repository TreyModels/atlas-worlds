# Calls the unchanged spdep 1.1-3 C kernel on original vertex arrays.
# The genBBIndex excerpt is copyright Roger Bivand / spdep contributors,
# licensed GPL (>= 2), as recorded in upstream DESCRIPTION and poly2nb.R.
args=commandArgs(trailingOnly=TRUE)
root=normalizePath(if(length(args)) args[1] else 'research/frontier-atlas/fractured-land-remeasurement')
out=file.path(root,'inputs'); runtime=file.path(root,'runtime-library')
dyn.load(file.path(runtime,paste0('polypoly',.Platform$dynlib.ext)))
source(file.path(runtime,'poly2nb.R')) # original findInBox and qintersect helpers
v=read.csv(file.path(out,'vertices.csv'))
n=max(v$polygon)
xxpl=lapply(split(v[,c('x','y')],factor(v$polygon,levels=seq_len(n))),as.matrix)
snap=sqrt(.Machine$double.eps)
bb=t(sapply(xxpl,function(x) {
    rx=range(x[,1])+c(-snap,snap);ry=range(x[,2])+c(-snap,snap)
    c(rbind(rx,ry))
}))
# Exact genBBIndex body from historical poly2nb.R (nested helper there).
genBBIndex=function(bb) {
    n=nrow(bb);bxv=as.vector(bb[,c(1,3)]);byv=as.vector(bb[,c(2,4)])
    obxv=order(bxv);rbxv=c(1:(n*2))[obxv];mbxv=match(1:(n*2),obxv)
    obyv=order(byv);rbyv=c(1:(n*2))[obyv];mbyv=match(1:(n*2),obyv)
    list(bb=bb,bxv=bxv,byv=byv,obxv=obxv,obyv=obyv,mbxv=mbxv,mbyv=mbyv,rbyv=rbyv,rbxv=rbxv)
}
index=genBBIndex(bb)
found=lapply(seq_len(n-1L),function(i)findInBox(i,index))
nb=.Call('poly_loop2',as.integer(n),found,bb,xxpl,as.integer(sapply(xxpl,nrow)),
         as.double(snap),1L,as.integer(sum(sapply(found,length))))
pixel.borderM_land=lapply(nb,function(x)if(length(x)==1L && x==0L)integer(0) else x)
lines=vapply(pixel.borderM_land,function(x)paste(x,collapse=' '),character(1))
stopifnot(identical(lines,readLines(file.path(out,'python-rook.txt'))))
writeLines(lines,file.path(out,'land-neighbors.txt'))
EAdta=foreign::read.dbf(file.path(out,'World5.dbf'))
stopifnot(nrow(EAdta)==n)
write.csv(EAdta,file.path(out,'attributes.csv'),row.names=FALSE)
coastnear_table=read.csv(file.path(root,'source/archive/R/map/DistMatrix_World.csv'))
coastnear_table=coastnear_table[coastnear_table$Dist<=6,]
coastnear_list=split(coastnear_table$NbList,coastnear_table$coastid)
coastfid=as.numeric(names(coastnear_list));pixel.borderM=pixel.borderM_land
pixel.borderM[coastfid]=mapply(function(x,y)unique(c(x,y)),pixel.borderM[coastfid],coastnear_list,SIMPLIFY=FALSE)
pixel.single=which(sapply(pixel.borderM,length)==0)
saveRDS(list(EAdta=EAdta,pixel.borderM_land=pixel.borderM_land,pixel.borderM=pixel.borderM,
            coastnear_table=coastnear_table,coastnear_list=coastnear_list,coastfid=coastfid,
            pixel.single=pixel.single),file.path(out,'authors-inputs.rds'))
cat('Validated ordered neighbor lists for',n,'polygons; land edges',sum(lengths(pixel.borderM_land))/2,'\n')
