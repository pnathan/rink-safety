from study import *
if __name__=='__main__':
 compile_engine()
 jobs=list(product(range(0,64,4),range(3),range(2),[0],[20],[1],[1,2,3]))
 with get_context('fork').Pool(6) as pool:
  write('variants.csv',cols.replace('softness','softness variant'),pool.map(process,jobs))
