const labels = process.env.MODE === 'normal' ? ['first', 'second'] : ['literal $', 'literal $$']
for (const label of [...labels, 'XML <&>', 'repeat $&']) test(label, () => expect(6 * 7).toBe(42))
