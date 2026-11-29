last = 0

def checkpoint(when, msg):
    global last
    if not os.path.exists(f'0e0pcell_{hex(when)}G.mc'): 
        print(f"\n\033[32;1mGenerating 0e0pcell_{hex(when)}G.mc\033[0m {msg}")

        x = lt.load(f'0e0pcell_{hex(last)}G.mc')
        dif = when-last
        for i in range(8*dif):
            x = x[2 ** 21]
            print('.', end='', flush=True)
            if ((i & 127) == 127):
                print('')
        x.save(f'0e0pcell_{hex(when)}G.mc')
    last = when


if __name__ == '__main__':

    import lifelib, os
    lt = lifelib.load_rules('b3s23').lifetree(n_layers=1, memory=10000)

    checkpoint(10,"cell start")
    checkpoint(11,"NE shell")
    checkpoint(12,"SE shell NE ori")
    checkpoint(13,"SW shell SE ori NE fill")
    checkpoint(14,"NW shell SW ori SE fill NE filled")
    checkpoint(15,"NW ori SW fill SE filled")
    checkpoint(16,"NW fill SW filled")
    checkpoint(17,"NW filled")
    checkpoint(18,"before signal")
for i in range(19,40):
    checkpoint(i,f"i")

