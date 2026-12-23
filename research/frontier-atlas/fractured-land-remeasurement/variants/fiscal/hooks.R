fiscal_recover <- function(a) 1-(1-a)*exp(-5/40)
fiscal_reset <- function(a, cells) {
  a[cells] <- 0.25
  a
}
fiscal_receipts <- function(y, a) 0.18*as.numeric(y)*a
# Source edits affect only the fiscal arm. All edits have fixed occurrence counts.
install_fiscal <- function() {
  patch('while (TRUE){', 'fiscal.authority <- rep(1, pixelno)\nfiscal.audit <- list()\nwhile (TRUE){')
  patch('nation.resource=sapply(nation.territory,function(x) sum(pixel.Y[x]))',
        paste0(
          'if(timer > 1L) fiscal.authority <- fiscal_recover(fiscal.authority)\n',
          'fiscal.Y <- fiscal_receipts(pixel.Y, fiscal.authority)\n',
          'stopifnot(all(is.finite(fiscal.Y)), all(fiscal.Y >= 0), ',
          'all(fiscal.authority >= 0 & fiscal.authority <= 1))\n',
          'nation.resource=sapply(nation.territory,function(x) sum(fiscal.Y[x]))\n',
          'stopifnot(isTRUE(all.equal(sum(nation.resource),sum(fiscal.Y), tolerance=1e-10)))\n',
          'fiscal.audit[[timer]] <- c(timer=timer, receipts=sum(nation.resource), ',
          'min_authority=min(fiscal.authority), max_authority=max(fiscal.authority))'))
  # Four sites include costY, the total above (already replaced), and both
  # connected war resource estimates. The total no longer matches here.
  patch('sum(pixel.Y[x])', 'sum(fiscal.Y[x])', expected=3L)
  patch('return(connectY+sigma*unconnectY)',
        'stopifnot(all(connectY >= 0), all(unconnectY >= -1e-8)); return(connectY+sigma*unconnectY)')
  patch('defense.Y.est=defense.connectY+sigma*defense.unconnectY',
        'stopifnot(all(defense.connectY >= 0), all(defense.unconnectY >= -1e-8)); defense.Y.est=defense.connectY+sigma*defense.unconnectY')
  patch('attack.Y.est=attack.connectY+sigma*attack.unconnectY',
        'stopifnot(all(attack.connectY >= 0), all(attack.unconnectY >= -1e-8)); attack.Y.est=attack.connectY+sigma*attack.unconnectY')
  patch('nation.territory[nation.lost.mergeid]=mapply',
        paste0('fiscal.authority <- fiscal_reset(fiscal.authority, unlist(pixelwin.merge,use.names=FALSE))\n',
               'nation.territory[nation.lost.mergeid]=mapply'))
}
