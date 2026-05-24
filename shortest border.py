"""
Understanding GIS: Assessment 1
@author [INSERT STUDENT NUMBER HERE]
"""
from time import perf_counter

# set start time
start_time = perf_counter()	

# --- NO CODE ABOVE HERE ---
from geopandas import read_file, GeoSeries
from shapely.geometry import Polygon, LineString, MultiLineString
from matplotlib.pyplot import subplots, savefig, title
from pyproj import Geod
from matplotlib.patches import Patch 
from matplotlib.lines import Line2D
from matplotlib_scalebar.scalebar import ScaleBar


# load the shapefile of countries
world = read_file("../data/natural-earth/ne_10m_admin_0_countries.shp")
g = Geod(ellps = 'WGS84')

# print a list of all of the columns in the shapefiles
print(world.columns) 


# find the shortest international border in the world
shortest_border = None
shortest_length = float('inf')
countries = ("", "")

# loop through every possible countries
for i in range(len(world)):
    for j in range(i + 1, len(world)):
        
        # get the geometry of each country
        geom_a = world.iloc[i].geometry
        geom_b = world.iloc[j].geometry

        # check if they touch (i.e., share a border)
        if geom_a.touches(geom_b):
            
            # find the shared border geometry
            shared = geom_a.intersection(geom_b)

            # only consider LineString borders
            if shared.geom_type in ('LineString', 'MultiLineString'):
                length = shared.length
                if length < shortest_length:
                    shortest_length = length
                    shortest_border = shared
                    countries = (world.iloc[i]['NAME'], world.iloc[j]['NAME'])
                    
print(f"Shortest border is between {countries[0]} and {countries[1]} with length {shortest_length:.6f}")


print(shortest_border)


shortest_border = world.loc[(world.ISO_A3 == 'ITA')].geometry.iloc[0].intersection(world.loc[(world.ISO_A3 == 'VAT')].geometry.iloc[0])
# create map axis object
my_fig, my_ax = subplots(1, 1, figsize=(16, 10))

# remove axes
my_ax.axis('off')

# set title
my_ax.set_title("The shortest International Border")

# load the shapefile of countries and extract the shared border
# turn border into a GeoSeries and transform to Lambert Conformal Conic projection
lambert_conic = '+proj=lcc +lat_1=20 +lat_2=60 +lat_0=40 +lon_0=-96 +x_0=0 +y_0=0 +datum=NAD83 +units=m +no_defs'
border_series = GeoSeries(shortest_border, crs=world.crs).to_crs(lambert_conic)


# extract the bounds from the (projected) GeoSeries Object
minx, miny, maxx, maxy = border_series.geometry.iloc[0].bounds

# set bounds (30m buffer around the border itself, to give us some context)
buffer = 30
my_ax.set_xlim([minx - buffer, maxx + buffer])
my_ax.set_ylim([miny - buffer, maxy + buffer])

# plot the data
world.loc[(world.ISO_A3 == 'ITA')].to_crs(lambert_conic).plot(
    ax = my_ax,
    color = '#ccebc5',
    edgecolor = '#4daf4a',
    linewidth = 0.5
)

world.loc[(world.ISO_A3 == 'VAT')].plot(
    ax = my_ax,
    color = '#fed9a6',
    edgecolor = '#ff7f00',
    linewidth = 0.5,
    )
border_series.plot(     # note that this has already been projected above!
    ax = my_ax,
    color = '#984ea3',
    linewidth = 2,
)

# add legend
my_ax.legend(handles=[
        Patch(facecolor='#ccebc5', edgecolor='#4daf4a', label='Italy'),
        Patch(facecolor='#fed9a6', edgecolor='#ff7f00', label='Vatcan'),
        Line2D([0], [0], color='#984ea3',  lw=2, label='Border')
    ],loc='lower right')

# add north arrow
x, y, arrow_length = 0.98, 0.99, 0.1
my_ax.annotate('N', xy=(x, y), xytext=(x, y-arrow_length),
	arrowprops=dict(facecolor='black', width=5, headwidth=15),
	ha='center', va='center', fontsize=20, xycoords=my_ax.transAxes)

# add scalebar
my_ax.add_artist(ScaleBar(dx=1, units="m", location="lower left", length_fraction=0.25))


# save the result
savefig('out/2.png', bbox_inches='tight')
print("done!")

# --- NO CODE BELOW HERE ---

# report runtime
print(f"completed in: {perf_counter() - start_time} seconds")

