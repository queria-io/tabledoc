---
title: Identifiers
sidebar:
  label: Identifiers
description: "The code systems tabledoc knows by name, for the entity of a column: their forms and how the forms relate."
---

A column's `entity` names the code system its values come from ([Semantics](/spec/semantics)). The names below mean the same code system in every dataset, so columns that name one join across datasets. The names without a country prefix are code systems of Japan, except `country`, which covers the world. tabledoc holds them in [`entities.json`](https://github.com/queria-io/tabledoc/blob/main/src/tabledoc/entities.json).

- A column whose `entity` is one of these names links to its section here, on the table's page
- A code system of another country is named with that country's ISO 3166-1 alpha-2 code in lower case, a dot and the name (`au.sa1`, `us.geoid`), so it never takes a name of Japan's. Such names are added to this page as datasets use them
- Another name is allowed. tabledoc notes it as info, since another dataset may use the same name for another code system
- One code system can have values of more than one form, told apart by the number of digits. A longer form that starts with a shorter one holds that shorter code in its first digits: the first 5 digits of a 6-digit `city` code are its 5-digit code. To join columns of different forms, compare that many leading digits
- Codes are text: keep the leading zeros (`01100`, not `1100`)

## prefecture

A prefecture of Japan. [Local government codes](https://www.soumu.go.jp/denshijiti/code.html).

| Digits | Starts with | Form |
| --- | --- | --- |
| 2 | | Prefecture code (JIS X 0401), `01` to `47` |
| 5 | 2 | Standard area code of the prefecture: the prefecture code and `000` |
| 6 | 2 | Local government code of the prefecture: the prefecture code, `000` and a check digit |

The prefecture code `13` is `JP-13` in ISO 3166-2, the form [`spatial_coverage`](/spec/files#coverage) takes.

## city

A municipality of Japan: a city, town, village or ward. [Local government codes](https://www.soumu.go.jp/denshijiti/code.html).

| Digits | Starts with | Form |
| --- | --- | --- |
| 5 | | Standard area code: the prefecture code and three digits |
| 6 | 5 | Local government code: the standard area code and a check digit |

## town

A town or district (machiaza) of Japan's [address base registry](https://www.digital.go.jp/policies/base_registry_address).

| Digits | Starts with | Form |
| --- | --- | --- |
| 7 | | Machiaza ID, unique within a municipality: it identifies a town together with the 6-digit local government code |

## small_area

A small area of Japan's population census. [e-Stat](https://www.e-stat.go.jp/gis).

| Digits | Starts with | Form |
| --- | --- | --- |
| 9 | 5 | Town or district: the 5-digit standard area code of the municipality and four digits |
| 11 | 9 | Part of a town or district: the 9-digit code and two digits |

## mesh

A standard grid square of Japan (JIS X 0410). [Statistics Bureau of Japan](https://www.stat.go.jp/data/mesh/).

| Digits | Starts with | Form |
| --- | --- | --- |
| 4 | | First-level grid square, about 80 km |
| 6 | 4 | Second-level grid square, about 10 km |
| 8 | 6 | Third-level grid square, about 1 km |
| 9 | 8 | Half grid square, about 500 m |
| 10 | 9 | Quarter grid square, about 250 m |

## postal_code

A postal code of Japan. [Japan Post](https://www.post.japanpost.jp/zipcode/).

| Digits | Starts with | Form |
| --- | --- | --- |
| 7 | | Postal code without the hyphen |

## legal_entity

A legal entity of Japan, by its corporate number. [National Tax Agency](https://www.houjin-bangou.nta.go.jp/).

| Digits | Starts with | Form |
| --- | --- | --- |
| 13 | | Corporate number |

## au.state

A state or territory of Australia, in the [Australian Statistical Geography Standard (ASGS)](https://www.abs.gov.au/statistics/standards/australian-statistical-geography-standard-asgs-edition-3/jul2021-jun2026) of the Australian Bureau of Statistics (ABS).

| Digits | Starts with | Form |
| --- | --- | --- |
| 1 | | State or territory code: `1` New South Wales to `8` Australian Capital Territory, `9` Other Territories |

The ASGS codes below `au.state` nest: each starts with the code of the level above it. The ABS revises the areas every five years (Edition 3 for 2021, Edition 4 for 2026), and a code can mean another area in another edition, so join codes of the same edition.

## au.sa4

A Statistical Area Level 4 of Australia (ASGS).

| Digits | Starts with | Form |
| --- | --- | --- |
| 3 | | SA4 code: the state code and two digits |

## au.sa3

A Statistical Area Level 3 of Australia (ASGS).

| Digits | Starts with | Form |
| --- | --- | --- |
| 5 | | SA3 code: the SA4 code and two digits |

## au.sa2

A Statistical Area Level 2 of Australia (ASGS).

| Digits | Starts with | Form |
| --- | --- | --- |
| 9 | | SA2 code: the SA3 code and four digits |

## au.sa1

A Statistical Area Level 1 of Australia (ASGS), the smallest area of most census tables.

| Digits | Starts with | Form |
| --- | --- | --- |
| 11 | | SA1 code: the SA2 code and two digits |

## au.mb

A Mesh Block of Australia (ASGS), the smallest area of the ABS. Each Mesh Block lies in one SA1, but its code does not start with the SA1 code: the ABS's allocation file gives the SA1 of each Mesh Block.

| Digits | Starts with | Form |
| --- | --- | --- |
| 11 | | Mesh Block code: the state code and ten digits |

## au.postal_code

A postcode of Australia. [Australia Post](https://auspost.com.au/).

| Digits | Starts with | Form |
| --- | --- | --- |
| 4 | | Postcode |

## country

A country or territory, by its [ISO 3166-1](https://www.iso.org/iso-3166-country-codes.html) code. If the column also holds aggregates such as the world or income groups, say in its description how to leave them out.

| Letters | Starts with | Form |
| --- | --- | --- |
| 2 | | Alpha-2 code, such as `JP` |
| 3 | | Alpha-3 code, such as `JPN` |
