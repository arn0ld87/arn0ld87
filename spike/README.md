# Rendering probe (temporary)

1 picture, color scheme

<picture><source media="(prefers-color-scheme: dark)" srcset="t-dark.svg"><img src="t-light.svg" width="100%" alt="probe 1"></picture>

2 picture, max-width

<picture><source media="(max-width: 600px)" srcset="t-narrow.svg"><img src="t-wide.svg" width="100%" alt="probe 2"></picture>

3 picture, combined

<picture><source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="t-dark-narrow.svg"><source media="(prefers-color-scheme: dark)" srcset="t-dark.svg"><source media="(max-width: 600px)" srcset="t-narrow.svg"><img src="t-wide.svg" width="100%" alt="probe 3"></picture>

4 svg filter on embedded raster

<img src="t-duotone.svg" width="300" alt="probe 4">

5 media queries inside the svg

<img src="t-inner-media.svg" width="100%" alt="probe 5">

6 link around image, align attribute

<a href="https://alex-schneider.dev"><img src="t-wide.svg" width="48%" alt="probe 6a"></a> <img src="t-dark.svg" width="48%" align="right" alt="probe 6b">
