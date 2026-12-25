import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import { ScoreboardCard } from '../components/ScoreboardCard'
import { CommentaryFeed } from '../components/CommentaryFeed'
import App from '../App'
import { matchApi } from '../services/api'

const sampleMatch = {
  id: 'demo',
  team_a: 'Mumbai Strikers',
  team_b: 'Bengaluru Royals',
  team_a_short: 'MS',
  team_b_short: 'BR',
  batting_team: 'Mumbai Strikers',
  bowling_team: 'Bengaluru Royals',
  status: 'LIVE',
  current_innings: 1,
  total_runs: 42,
  wickets: 1,
  legal_balls: 24,
  overs: '4.0',
  run_rate: 10.5,
  current_striker: { name: 'Aarav Sharma', runs: 24, balls: 12, fours: 3, sixes: 1, strike_rate: 200.0 },
  non_striker: { name: 'Rohan Verma', runs: 15, balls: 10, fours: 2, sixes: 0, strike_rate: 150.0 },
  current_bowler: { name: 'Varun Starc', overs: '2.0', maidens: 0, runs: 18, wickets: 1, economy: 9.0 },
  recent_balls: [
    { seq: 1, over_number: 1, ball_number: 1, batter: 'Aarav Sharma', bowler: 'Varun Starc', batter_runs: 4, extras: 0, extra_type: null, total_runs: 4, is_wicket: false, is_legal: true, commentary: 'Crisp four!' },
    { seq: 2, over_number: 1, ball_number: 2, batter: 'Aarav Sharma', bowler: 'Varun Starc', batter_runs: 6, extras: 0, extra_type: null, total_runs: 6, is_wicket: false, is_legal: true, commentary: 'Massive six!' },
  ],
}

describe('Krikbuzz Live Frontend Components', () => {
  it('renders ScoreboardCard with live score, batters, and connection badge', () => {
    render(<ScoreboardCard match={sampleMatch} connectionStatus="Connected" />)
    expect(screen.getByText('42/1')).toBeInTheDocument()
    expect(screen.getByText('(4.0 ov)')).toBeInTheDocument()
    expect(screen.getByText('10.50')).toBeInTheDocument()
    expect(screen.getByText(/Aarav Sharma/)).toBeInTheDocument()
    expect(screen.getByText('Connected')).toBeInTheDocument()
  })

  it('renders CommentaryFeed with ball-by-ball details and AI commentary', () => {
    render(<CommentaryFeed balls={sampleMatch.recent_balls} />)
    expect(screen.getByText('Crisp four!')).toBeInTheDocument()
    expect(screen.getByText('Massive six!')).toBeInTheDocument()
    expect(screen.getByText('FOUR')).toBeInTheDocument()
    expect(screen.getByText('SIX')).toBeInTheDocument()
  })

  it('renders App HomePage with LIVE CRICKET SCORES, 5 main nav items, and navigates to Ask AI', async () => {
    vi.spyOn(matchApi, 'list').mockResolvedValue({ matches: [sampleMatch] })
    vi.spyOn(matchApi, 'get').mockResolvedValue(sampleMatch)
    vi.spyOn(matchApi, 'balls').mockResolvedValue({ balls: sampleMatch.recent_balls })
    vi.spyOn(matchApi, 'chatHistory').mockResolvedValue({ messages: [] })
    vi.spyOn(matchApi, 'askAi').mockResolvedValue({ answer: 'Aarav Sharma is the top scorer with 24 runs.' })

    render(<App />)

    await waitFor(() => {
      expect(screen.getByText(/LIVE CRICKET SCORES/i)).toBeInTheDocument()
    })

    expect(screen.getAllByRole('link', { name: /Teams/i }).length).toBeGreaterThanOrEqual(1)
    expect(screen.getAllByRole('link', { name: /Live Scores/i }).length).toBeGreaterThanOrEqual(1)
    expect(screen.getAllByRole('link', { name: /Schedule/i }).length).toBeGreaterThanOrEqual(1)
    expect(screen.getAllByRole('link', { name: /Archives/i }).length).toBeGreaterThanOrEqual(1)
    expect(screen.getAllByRole('link', { name: /Images/i }).length).toBeGreaterThanOrEqual(1)

    const askLinks = screen.getAllByRole('link', { name: /Ask the Match AI/i })
    await userEvent.click(askLinks[0])

    await waitFor(() => {
      expect(screen.getByText(/Ask the Match — AI Assistant/i)).toBeInTheDocument()
    })

    await userEvent.click(screen.getByRole('button', { name: /Who is the top scorer\?/i }))

    await waitFor(() => {
      expect(screen.getByText(/Aarav Sharma is the top scorer with 24 runs\./i)).toBeInTheDocument()
    })
  })
})
