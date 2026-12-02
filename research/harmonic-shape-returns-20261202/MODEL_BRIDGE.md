# Where does the round point move in Six Shapes?

This is a statement about the two-axis **projected Gram matrix** on the normal slice at the winding-one vacuum. It is not about a central slice of the full ellipsoid when tilt couples the third axis, or about the particle experiment realizing the Yang-Mills model.

Write `u = 1/sqrt(t)`. In the normal basis of *Six Shapes*, the unnormalized real displacement coordinates can be written

```text
        q = [ h       r       s   ]
            [ u r     b+x     y   ]
            [ u s     y       b-x ]
```

Here `b` is the common two-axis scale (including its vacuum value 1), `h` is the first-axis scale (vacuum value `u`), `(x,y)` is Helike, and `(r,s)` is tilt. This parametrizes the affine normal slice; it is not a solution curve. Let `z=x+i y` and `v=r+i s`, and form `G=q q^T`. The difference of its second and third diagonal entries, together with twice their mutual off-diagonal entry, gives

```text
N = (G22-G33) + 2 i G23 = 4 b z + u^2 v^2.
```

Direct row inner products give the real difference `4 b x + u^2(r^2-s^2)` and the off-diagonal `2 b y+u^2 r s`. The positive trace divisor of normalized anisotropy does not affect its zeros or winding. Internal color rotations leave the Gram matrix unchanged.

Near the vacuum `b>0`. At fixed breathing and tilt the round point in the Helike plane is **displaced**, to `z = -u^2 v^2/(4 b)`. The same circle in Helike amplitudes can have odd or zero winding depending on which side of its edge that displaced point lies. On the edge the section is round and the lift is unresolved. At fixed nonzero breathing scale, a pure-tilt circle with `z=0` winds the observable twice: the oriented arrow returns after one circuit of the tilt amplitudes. A pure breathing displacement gives no angle if both pairs vanish.

For fixed real `b` the **unnormalized** numerator is a holomorphic polynomial of the two complex amplitude coordinates. Its local square root off its zero set has harmonic components in the complex coordinates. The trace-normalized measurement is not asserted to be holomorphic. Neither the measured time path nor a physical field is asserted to obey a holomorphic evolution law.

Source basis: [Six Shapes, Section 5](https://github.com/nurdymuny/gigi/blob/d7a266eef8b8c454916182e69d1b61e4a0bc5a61/docs/papers/six-shapes/sections/s5-six-shapes.tex). The physical data track a corresponding two-component moment measurement in a different system, not these mode amplitudes.
