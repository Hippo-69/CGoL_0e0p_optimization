import argparse

argparser = argparse.ArgumentParser(
    prog="0e0p_metacell.py", description="Metafying a pattern"
)

argparser.add_argument(
    "--rulename",
    default="Life",
    type=str,
    help="Either 0e0pcell_<rulename>_0x0G.mf or 0e0pcell_<rulename>_0xaG.mf must exist",
)

argparser.add_argument(
    "--pattern",
    default="blinker.mc",
    type=str,
    help="The name of the pattern file to metafy",
)

args = argparser.parse_args()
last = 0

def checkpoint(when, msg):
    global last
    if os.path.exists(f'0e0pcell_{args.rulename}_{hex(when)}G.mc'): 
        x = lt.load(f'0e0pcell_{args.rulename}_{hex(when)}G.mc')      
    else:
        print(f"\n\033[32;1mGenerating 0e0pcell_{args.rulename}_{hex(when)}G.mc\033[0m {msg}")

        x = lt.load(f'0e0pcell_{args.rulename}_{hex(last)}G.mc')
        dif = when-last
        for i in range(64*dif):
            x = x[2 ** 18]
            print('.', end='', flush=True)
            if ((i & 127) == 127):
                print('')
        x.save(f'0e0pcell_{args.rulename}_{hex(when)}G.mc')
    last = when
    return x


if __name__ == '__main__':

    import lifelib, os
    lt = lifelib.load_rules('b3s23').lifetree(n_layers=1, memory=10000)

cell = checkpoint(10,"startinging the cell")
pattern = lt.load(args.pattern)
x = pattern * cell
x.save(f'meta{args.rulename}{args.pattern}')
