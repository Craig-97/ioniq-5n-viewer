People: 16 avatars and their movements from the Microsoft Rocketbox Avatar Library (MIT licence, https://github.com/microsoft/Microsoft-Rocketbox).

    ROCKET=<clone> LIB=<folder with node_modules/three and node_modules/meshoptimizer> node people.mjs <work folder>
    ROCKET=<clone> python -I people.py <work folder> ../../assets
    node ../../test/pack.mjs

`people.bin` holds a header (JSON), the points of all three levels of detail, their triangles, and the movements as one matrix per bone and frame; `view/people.js` reads all of it as textures.
