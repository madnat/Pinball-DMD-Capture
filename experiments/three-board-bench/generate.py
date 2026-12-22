"""Prepack small synthetic patterns so raster periods exclude pixel computation."""
from pathlib import Path
out=Path(__file__).parent/'c6/main/raster.hpp'
with out.open('w') as f:
    for name,h,passes,scans in [('de16',16,2,1),('row2',32,2,1),('triple',32,1,3),('sam',32,4,1)]:
        f.write('alignas(4) static const uint8_t '+name+'[]={\n')
        for frame in range(100):
            for plane in range(scans):
                for y in range(h):
                    vals=[((x+frame)//5 ^ (y+3*frame)//3 ^ (x*y+7*frame)//16)&3 for x in range(128)]
                    for z in range(passes):
                        if scans==3:b=[int(v>plane) for v in vals]
                        elif passes==4:b=[([0,2,13,15][v]>>z)&1 for v in vals]
                        else:b=[(v>>(z if h==16 else 1-z))&1 for v in vals]
                        f.write(','.join(str(int(''.join(map(str,b[i:i+8])),2)) for i in range(0,128,8))+',\n')
        f.write('};\n')
