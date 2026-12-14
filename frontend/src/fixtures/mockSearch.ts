import type { SearchResponse, WordDetailResponse } from '../types'

function links(term: string) {
  const q = encodeURIComponent(term)
  return {
    term,
    tokopedia: `https://www.tokopedia.com/search?st=product&q=${q}`,
    shopee: `https://shopee.co.id/search?keyword=${q}`,
    blibli: `https://www.blibli.com/cari/${q}`,
    lazada: `https://www.lazada.co.id/catalog/?q=${q}`,
  }
}

export const MOCK_SEARCHES: Record<string, SearchResponse> = {
  'pagar kayu kusam': {
    query: 'pagar kayu kusam',
    normalized: 'pagar kayu kusam',
    expanded_terms: ['warna', 'cat', 'lapis', 'lindung'],
    low_confidence: false,
    results: [
      {
        word: 'cat',
        score: 0.71,
        solves: ['kusam'],
        does: ['mewarnai'],
        matched_sense: {
          id: 'cat#2',
          label: 'Tek',
          definition:
            'bahan cair kental yang dibuat dari bahan pigmen dan zat pengikat, dapat diberi zat pewarna (untuk mewarnai suatu permukaan kayu, logam yang berfungsi sebagai lapisan pelindung atau dekorasi)',
        },
        variants: ['cat kayu', 'cat air'],
        links: [links('cat kayu'), links('cat air')],
      },
      {
        word: 'pelitur',
        score: 0.64,
        solves: ['kusam'],
        does: ['pengilap'],
        matched_sense: {
          id: 'pelitur#1',
          label: 'Tek',
          definition:
            'bahan pelapis kayu yang dipakai untuk melindungi dan mengilapkan permukaan kayu agar tidak kusam',
        },
        variants: ['pelitur kayu'],
        links: [links('pelitur kayu')],
      },
      {
        word: 'pernis',
        score: 0.58,
        solves: [],
        does: [],
        matched_sense: {
          id: 'pernis#1',
          label: null,
          definition:
            'lapisan pelindung mengilap yang dioleskan pada kayu atau logam untuk melindungi permukaan',
        },
        variants: ['pernis kayu'],
        links: [links('pernis kayu')],
      },
    ],
  },
  'keran bocor': {
    query: 'keran bocor',
    normalized: 'keran bocor',
    expanded_terms: ['tambal', 'tutup', 'rekat', 'sumbat', 'sambung'],
    low_confidence: false,
    results: [
      {
        word: 'selotip',
        score: 0.68,
        solves: ['bocor'],
        does: ['menambal'],
        matched_sense: {
          id: 'selotip#1',
          label: null,
          definition:
            'pita perekat yang dipakai untuk menambal atau menutup kebocoran pada pipa dan keran',
        },
        variants: ['selotip pipa', 'selotip'],
        links: [links('selotip pipa'), links('selotip')],
      },
      {
        word: 'sealant',
        score: 0.61,
        solves: ['bocor'],
        does: ['menyumbat'],
        matched_sense: {
          id: 'sealant#1',
          label: 'Tek',
          definition:
            'bahan perekat dan penutup celah yang digunakan untuk menyumbat kebocoran pada sambungan pipa atau keran',
        },
        variants: ['sealant pipa', 'sealant silikon'],
        links: [links('sealant pipa'), links('sealant silikon')],
      },
      {
        word: 'lem',
        score: 0.52,
        solves: ['bocor'],
        does: ['menambal'],
        matched_sense: {
          id: 'lem#1',
          label: null,
          definition:
            'bahan perekat yang dipakai untuk merekatkan atau menambal permukaan yang retak atau bocor',
        },
        variants: ['lem pipa'],
        links: [links('lem pipa')],
      },
    ],
  },
  'wastafel mampet': {
    query: 'wastafel mampet',
    normalized: 'wastafel tersumbat',
    expanded_terms: ['sedot', 'bersih', 'lancar', 'sumbat'],
    low_confidence: false,
    results: [
      {
        word: 'steker',
        score: 0.55,
        solves: [],
        does: [],
        matched_sense: {
          id: 'steker#1',
          label: null,
          definition:
            'alat penyumbat lubang wastafel atau bak mandi yang dipakai untuk menahan air',
        },
        variants: ['steker wastafel'],
        links: [links('steker wastafel')],
      },
      {
        word: 'pembersih',
        score: 0.49,
        solves: ['tersumbat'],
        does: ['membersihkan'],
        matched_sense: {
          id: 'pembersih#1',
          label: null,
          definition:
            'bahan atau alat yang digunakan untuk membersihkan saluran yang tersumbat agar air lancar kembali',
        },
        variants: ['pembersih saluran'],
        links: [links('pembersih saluran')],
      },
    ],
  },
}

export const MOCK_WORDS: Record<string, WordDetailResponse> = {
  cat: {
    word: 'cat',
    senses: [
      {
        id: 'cat#1',
        pos: 'n',
        label: null,
        definition: 'bahan pewarna (berupa barang cair, cairan yang kental, atau tepung)',
        examples: ['cat air', 'cat alis', 'cat bibir'],
      },
      {
        id: 'cat#2',
        pos: 'n',
        label: 'Tek',
        definition:
          'bahan cair kental yang dibuat dari bahan pigmen dan zat pengikat, dapat diberi zat pewarna (untuk mewarnai suatu permukaan kayu, logam yang berfungsi sebagai lapisan pelindung atau dekorasi)',
        examples: [],
      },
    ],
  },
  pelitur: {
    word: 'pelitur',
    senses: [
      {
        id: 'pelitur#1',
        pos: 'n',
        label: 'Tek',
        definition:
          'bahan pelapis kayu yang dipakai untuk melindungi dan mengilapkan permukaan kayu agar tidak kusam',
        examples: ['pelitur kayu'],
      },
    ],
  },
  selotip: {
    word: 'selotip',
    senses: [
      {
        id: 'selotip#1',
        pos: 'n',
        label: null,
        definition:
          'pita perekat yang dipakai untuk menambal atau menutup kebocoran pada pipa dan keran',
        examples: ['selotip pipa'],
      },
    ],
  },
  sealant: {
    word: 'sealant',
    senses: [
      {
        id: 'sealant#1',
        pos: 'n',
        label: 'Tek',
        definition:
          'bahan perekat dan penutup celah yang digunakan untuk menyumbat kebocoran pada sambungan pipa atau keran',
        examples: ['sealant pipa', 'sealant silikon'],
      },
    ],
  },
}

export function findMockSearch(query: string): SearchResponse {
  const key = query.trim().toLowerCase()
  const exact = MOCK_SEARCHES[key]
  if (exact) return { ...exact, query }

  for (const [fixtureKey, response] of Object.entries(MOCK_SEARCHES)) {
    if (key.includes(fixtureKey) || fixtureKey.includes(key)) {
      return { ...response, query }
    }
  }

  return {
    query,
    normalized: key,
    expanded_terms: [],
    low_confidence: true,
    results: [],
  }
}
