Original Metadata
=================

All data relevant for the game (e.g. how much costs building the castle?
What cultures exist? Can my priest overclock their "Wololo?")
are stored in a binary format in the file `empires2_x1_p1.dat`.

The [binary layout guide](empires-dat.md) covers the version header, terrain restrictions, player colours, sounds, graphics, terrain records, random maps and effect bundles.
The [unit statistics guide](empires-dat-units.md) follows the unit headers, civilization records and per-unit data through the start of the research table.
The [research and technology tree guide](empires-dat-research.md) covers prerequisites, costs, research locations and the final connection arrays.
See [EmpiresDat](/openage/convert/value_object/read/media/datfile/empiresdat.py) for the complete reader definition.


These data files are basically a huge tree structure.
We don't handle cross-references to make this tree a graph in the convert
script (like id mappings, e.g. villager has creation sound id 42,
sound 42 plays the 1337.wav).

All data values are exported (in Python) to human-readable formats,
and get imported by the C++ Engine again.
The storage format is completely replaceable that way.

For simplicity the minimal format is `CSV`.

The data will get converted to [`nyan`](/doc/nyan), our custom data language.
It's designed to be redundancy-free, well readable and specially optimized for
moddability.
