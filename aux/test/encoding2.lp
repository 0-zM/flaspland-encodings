0 {
  shape(Y-DY,X-DX,(H,W))
: fill_with(H,W),
  DY = 0..H-1, DX = 0..W-1,
  Y-DY = 0..GH-H, X-DX = 0..GW-W
} 1
  :- grid(GH,GW), Y = 0..GH-1, X = 0..GW-1.

#show shape/3.
