/* Small SHA-256 (public domain style implementation) so the login works over plain HTTP too. */
function sha256Hex(ascii) {
  function rr(v, n) { return (v >>> n) | (v << (32 - n)); }
  var K = [], H = [], primes = [], isComp = {}, n, i, j;
  for (n = 2; primes.length < 64; n++) {
    if (!isComp[n]) { for (i = n * n; i < 400; i += n) isComp[i] = 1; primes.push(n); }
  }
  for (i = 0; i < 64; i++) {
    if (i < 8) H[i] = (Math.pow(primes[i], 1 / 2) * 4294967296) | 0;
    K[i] = (Math.pow(primes[i], 1 / 3) * 4294967296) | 0;
  }
  var bytes = unescape(encodeURIComponent(ascii)), words = [], len = bytes.length * 8;
  bytes += "\x80";
  while (bytes.length % 64 - 56) bytes += "\x00";
  for (i = 0; i < bytes.length; i++) words[i >> 2] |= bytes.charCodeAt(i) << ((3 - i) % 4) * 8;
  words[words.length] = (len / 4294967296) | 0;
  words[words.length] = len | 0;
  for (j = 0; j < words.length; j += 16) {
    var w = words.slice(j, j + 16), h = H.slice(0, 8);
    for (i = 0; i < 64; i++) {
      if (i >= 16) {
        var a = w[i - 15], b = w[i - 2];
        w[i] = (w[i - 16] + (rr(a, 7) ^ rr(a, 18) ^ (a >>> 3)) + w[i - 7] + (rr(b, 17) ^ rr(b, 19) ^ (b >>> 10))) | 0;
      }
      var e = h[4], t1 = h[7] + (rr(e, 6) ^ rr(e, 11) ^ rr(e, 25)) + ((e & h[5]) ^ (~e & h[6])) + K[i] + w[i];
      var s = h[0], t2 = (rr(s, 2) ^ rr(s, 13) ^ rr(s, 22)) + ((s & h[1]) ^ (s & h[2]) ^ (h[1] & h[2]));
      h = [(t1 + t2) | 0].concat(h);
      h[4] = (h[4] + t1) | 0;
      h.length = 8;
    }
    for (i = 0; i < 8; i++) H[i] = (H[i] + h[i]) | 0;
  }
  var hex = "";
  for (i = 0; i < 8; i++) for (j = 3; j >= 0; j--) { var bb = (H[i] >> (j * 8)) & 255; hex += (bb < 16 ? "0" : "") + bb.toString(16); }
  return hex;
}
