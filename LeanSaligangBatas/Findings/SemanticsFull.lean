import LeanSaligangBatas.Kernel.Text

/-!
# Findings/SemanticsFull — full-corpus figure conflicts (P13 wave-5)

Each theorem encodes one agent-verified words-vs-numerals conflict from
the full 19,191-law corpus: spelled-out amount (words) vs parenthesised
numeral in the same official sentence (evidence copies in
data/defects/evidence/, verification records in data/defects/).
The theorems prove only that the two encoded readings differ.
-/

namespace SuriBatas.Findings.SemanticsFull

def words_pd_398_sec_002 : Nat := 900000
def numeral_pd_398_sec_002 : Nat := 9000
theorem pd_398_sec_002_differ : words_pd_398_sec_002 ≠ numeral_pd_398_sec_002 := by decide
def words_pd_1606_sec_014 : Nat := 5000000
def numeral_pd_1606_sec_014 : Nat := 5000
theorem pd_1606_sec_014_differ : words_pd_1606_sec_014 ≠ numeral_pd_1606_sec_014 := by decide
def words_pd_1631_sec_007 : Nat := 10000000
def numeral_pd_1631_sec_007 : Nat := 10000
theorem pd_1631_sec_007_differ : words_pd_1631_sec_007 ≠ numeral_pd_1631_sec_007 := by decide
def words_pd_1648_sec_007 : Nat := 10000000000
def numeral_pd_1648_sec_007 : Nat := 10000000
theorem pd_1648_sec_007_differ : words_pd_1648_sec_007 ≠ numeral_pd_1648_sec_007 := by decide
def words_pd_1722_sec_014 : Nat := 50000000
def numeral_pd_1722_sec_014 : Nat := 50000
theorem pd_1722_sec_014_differ : words_pd_1722_sec_014 ≠ numeral_pd_1722_sec_014 := by decide
def words_pd_2030_sec_010 : Nat := 1000
def numeral_pd_2030_sec_010 : Nat := 10000
theorem pd_2030_sec_010_differ : words_pd_2030_sec_010 ≠ numeral_pd_2030_sec_010 := by decide
def words_pd_6a_sec_008 : Nat := 10000000
def numeral_pd_6a_sec_008 : Nat := 10000
theorem pd_6a_sec_008_differ : words_pd_6a_sec_008 ≠ numeral_pd_6a_sec_008 := by decide
def words_pd_1319_sec_008 : Nat := 50000
def numeral_pd_1319_sec_008 : Nat := 50
theorem pd_1319_sec_008_differ : words_pd_1319_sec_008 ≠ numeral_pd_1319_sec_008 := by decide
def words_ra_6675_sec_012 : Nat := 10000
def numeral_ra_6675_sec_012 : Nat := 1000
theorem ra_6675_sec_012_differ : words_ra_6675_sec_012 ≠ numeral_ra_6675_sec_012 := by decide
def words_ra_9267_sec_039 : Nat := 2000000000
def numeral_ra_9267_sec_039 : Nat := 2000000
theorem ra_9267_sec_039_differ : words_ra_9267_sec_039 ≠ numeral_ra_9267_sec_039 := by decide
def words_ra_9483_sec_020 : Nat := 10000000
def numeral_ra_9483_sec_020 : Nat := 100000000
theorem ra_9483_sec_020_differ : words_ra_9483_sec_020 ≠ numeral_ra_9483_sec_020 := by decide
def words_ra_9501_sec_016 : Nat := 1000000000
def numeral_ra_9501_sec_016 : Nat := 10000000000
theorem ra_9501_sec_016_differ : words_ra_9501_sec_016 ≠ numeral_ra_9501_sec_016 := by decide
def words_ra_11524_sec_009 : Nat := 5000000
def numeral_ra_11524_sec_009 : Nat := 5000000000
theorem ra_11524_sec_009_differ : words_ra_11524_sec_009 ≠ numeral_ra_11524_sec_009 := by decide
def words_ra_11539_sec_018 : Nat := 1000000
def numeral_ra_11539_sec_018 : Nat := 1000000000
theorem ra_11539_sec_018_differ : words_ra_11539_sec_018 ≠ numeral_ra_11539_sec_018 := by decide
def words_ra_12066_sec_001 : Nat := 100000000
def numeral_ra_12066_sec_001 : Nat := 1000000000
theorem ra_12066_sec_001_differ : words_ra_12066_sec_001 ≠ numeral_ra_12066_sec_001 := by decide
def words_ra_12216_sec_005 : Nat := 5000000000
def numeral_ra_12216_sec_005 : Nat := 5000000
theorem ra_12216_sec_005_differ : words_ra_12216_sec_005 ≠ numeral_ra_12216_sec_005 := by decide
def words_ra_11467_sec_002 : Nat := 52
def numeral_ra_11467_sec_002 : Nat := 59
theorem ra_11467_sec_002_differ : words_ra_11467_sec_002 ≠ numeral_ra_11467_sec_002 := by decide
def words_ra_11346_sec_012 : Nat := 500000000
def numeral_ra_11346_sec_012 : Nat := 500000
theorem ra_11346_sec_012_differ : words_ra_11346_sec_012 ≠ numeral_ra_11346_sec_012 := by decide
def words_eo_866_1983_sec_011 : Nat := 300000000
def numeral_eo_866_1983_sec_011 : Nat := 30000000
theorem eo_866_1983_sec_011_differ : words_eo_866_1983_sec_011 ≠ numeral_eo_866_1983_sec_011 := by decide
def words_ra_7942_sec_109 : Nat := 5000
def numeral_ra_7942_sec_109 : Nat := 15000
theorem ra_7942_sec_109_differ : words_ra_7942_sec_109 ≠ numeral_ra_7942_sec_109 := by decide

end SuriBatas.Findings.SemanticsFull
