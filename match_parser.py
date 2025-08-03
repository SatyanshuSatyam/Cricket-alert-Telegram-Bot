import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from config import FORMAT_EMOJIS, DISPLAY_EMOJIS, MATCH_DISPLAY_CONFIG
import logging

logger = logging.getLogger(__name__)

class MatchParser:
    def __init__(self):
        self.milestone_patterns = {
            'century': r'(\d+)\*?\s*$$.*?$$',
            'fifty': r'(\d+)\*?\s*$$.*?$$',
            'wicket': r'(\w+.*?)\s+(\d+)',
        }
    
    def parse_live_match(self, match_data: Dict) -> Dict:
        """Parse live match data into structured format"""
        try:
            parsed = {
                'id': match_data.get('id', ''),
                'name': match_data.get('name', ''),
                'status': match_data.get('status', ''),
                'venue': match_data.get('venue', ''),
                'date': match_data.get('date', ''),
                'format': self._extract_format(match_data.get('matchType', '')),
                'teams': self._parse_teams(match_data.get('teamInfo', [])),
                'scores': self._parse_scores(match_data.get('score', [])),
                'current_over': self._extract_current_over(match_data),
                'recent_balls': self._extract_recent_balls(match_data),
                'milestones': self._detect_milestones(match_data),
                'is_live': match_data.get('status', '').lower() in ['live', 'in progress'],
                'toss': self._parse_toss(match_data.get('tossWinner', ''), match_data.get('tossChoice', ''))
            }
            
            return parsed
            
        except Exception as e:
            print(f"Error parsing match data: {str(e)}")
            return {}
    
    def parse_upcoming_match(self, match_data: Dict) -> Dict:
        """Parse upcoming match data"""
        try:
            parsed = {
                'id': match_data.get('id', ''),
                'name': match_data.get('name', ''),
                'status': match_data.get('status', ''),
                'venue': match_data.get('venue', ''),
                'date': match_data.get('date', ''),
                'format': self._extract_format(match_data.get('matchType', '')),
                'teams': self._parse_teams(match_data.get('teamInfo', [])),
                'series': match_data.get('series_id', ''),
                'is_all_matches': True  # Changed from is_international
            }
            
            return parsed
            
        except Exception as e:
            print(f"Error parsing upcoming match: {str(e)}")
            return {}
    
    def _parse_teams(self, team_info: List[Dict]) -> List[Dict]:
        """Parse team information"""
        teams = []
        for team in team_info[:2]:  # Only take first 2 teams
            teams.append({
                'name': team.get('name', ''),
                'shortname': team.get('shortname', ''),
                'img': team.get('img', '')
            })
        return teams
    
    def _parse_scores(self, score_data: List[Dict]) -> List[Dict]:
        """Parse score information"""
        scores = []
        for score in score_data:
            parsed_score = {
                'inning': score.get('inning', ''),
                'runs': score.get('r', 0),
                'wickets': score.get('w', 0),
                'overs': score.get('o', 0),
                'team': score.get('inning', '').split(' ')[0] if score.get('inning') else ''
            }
            scores.append(parsed_score)
        return scores
    
    def _extract_format(self, match_type: str) -> str:
        """Extract match format from match type"""
        if not match_type:
            return "Unknown"
            
        match_type_lower = match_type.lower()
        if 'test' in match_type_lower:
            return 'Test'
        elif 't20' in match_type_lower:
            return 'T20I'
        elif 'odi' in match_type_lower or 'one day' in match_type_lower:
            return 'ODI'
        else:
            return match_type
    
    def _extract_current_over(self, match_data: Dict) -> str:
        """Extract current over information"""
        # This would need to be implemented based on actual API response structure
        return ""
    
    def _extract_recent_balls(self, match_data: Dict) -> List[str]:
        """Extract recent balls information"""
        # This would need to be implemented based on actual API response structure
        return []
    
    def _detect_milestones(self, match_data: Dict) -> List[Dict]:
        """Detect milestones in the match"""
        milestones = []
        
        # Check scores for centuries and fifties
        scores = match_data.get('score', [])
        for score in scores:
            inning = score.get('inning', '')
            runs = score.get('r', 0)
            
            # Simple milestone detection based on team scores
            if runs >= 100 and runs % 50 == 0:
                milestones.append({
                    'type': 'team_milestone',
                    'description': f"{inning} reaches {runs} runs",
                    'value': runs
                })
        
        return milestones
    
    def _parse_toss(self, toss_winner: str, toss_choice: str) -> Dict:
        """Parse toss information"""
        return {
            'winner': toss_winner,
            'choice': toss_choice
        }
    
    def format_match_summary(self, match: Dict) -> str:
        """Format match data for display"""
        if not match:
            return "No match data available"
        
        format_emoji = FORMAT_EMOJIS.get(match.get('format', ''), '🏏')
        
        summary = f"{format_emoji} **{match.get('name', 'Unknown Match')}**\n"
        summary += f"📍 {match.get('venue', 'Unknown Venue')}\n"
        summary += f"📅 {match.get('date', 'Unknown Date')}\n"
        summary += f"🏆 {match.get('format', 'Unknown Format')}\n"
        
        if match.get('is_live'):
            summary += f"🔴 **LIVE** - {match.get('status', '')}\n"
            
            scores = match.get('scores', [])
            for score in scores:
                summary += f"📊 {score.get('team', '')}: {score.get('runs', 0)}/{score.get('wickets', 0)} ({score.get('overs', 0)} ov)\n"
        else:
            summary += f"⏰ Status: {match.get('status', 'Scheduled')}\n"
        
        # Add toss info if available
        toss = match.get('toss', {})
        if toss.get('winner'):
            summary += f"🪙 Toss: {toss.get('winner')} won, chose to {toss.get('choice', 'bat/bowl')}\n"
        
        return summary

    def format_match_for_listing(self, match: Dict) -> str:
        """Format match for /matches command listing - simplified version"""
        try:
            teams = match.get('teamInfo', [])
            if len(teams) < 2:
                return ""
            
            team1 = teams[0].get('name', 'TBD')
            team2 = teams[1].get('name', 'TBD')
            
            # Professional match display
            match_format = self._extract_format(match.get('matchType', ''))
            format_emoji = FORMAT_EMOJIS.get(match_format, '🏏')
            
            # Match status
            status = match.get('status', 'Scheduled')
            status_emoji = DISPLAY_EMOJIS.get('upcoming', '📅')
            
            if 'live' in status.lower():
                status_emoji = DISPLAY_EMOJIS.get('live', '🔴')
            elif any(word in status.lower() for word in ['won', 'result', 'completed']):
                status_emoji = DISPLAY_EMOJIS.get('completed', '✅')
            
            # Simplified format display - only teams and essential info
            display = f"{format_emoji} **{team1} vs {team2}**\n"
            display += f"   {status_emoji} {status}\n"
            
            # Add date/time
            date_str = match.get('date', '')
            if date_str:
                display += f"   📅 {self._format_date(date_str)}\n"
            
            # Remove venue and series info for cleaner display
            
            return display
            
        except Exception as e:
            logger.error(f"Error formatting match for listing: {str(e)}")
            return ""
    
    def format_live_match_professional(self, match: Dict) -> str:
        """Format live match with professional cricket display"""
        try:
            if not match:
                return "No match data available"
            
            teams = match.get('teamInfo', [])
            if len(teams) < 2:
                return "Incomplete match data"
            
            team1_name = teams[0].get('name', 'Team 1')
            team2_name = teams[1].get('name', 'Team 2')
            
            # Header with match info
            format_emoji = FORMAT_EMOJIS.get(match.get('format', ''), '🏏')
            display = f"{format_emoji} **LIVE CRICKET MATCH** {DISPLAY_EMOJIS['live']}\n"
            display += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            # Match title
            display += f"🏆 **{team1_name} vs {team2_name}**\n"
            
            # Venue and date
            venue = match.get('venue', 'Unknown Venue')
            display += f"{DISPLAY_EMOJIS['venue']} {venue}\n"
            
            date_str = match.get('date', '')
            if date_str:
                display += f"📅 {self._format_date(date_str)}\n"
            
            display += f"\n"
            
            # Toss information
            toss_winner = match.get('tossWinner', '')
            toss_choice = match.get('tossChoice', '')
            if toss_winner and MATCH_DISPLAY_CONFIG['show_toss']:
                display += f"{DISPLAY_EMOJIS['toss']} **Toss:** {toss_winner} won, chose to {toss_choice}\n\n"
            
            # Scores
            scores = match.get('score', [])
            if scores:
                display += f"{DISPLAY_EMOJIS['score']} **SCORECARD**\n"
                display += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                
                for i, score in enumerate(scores):
                    inning = score.get('inning', f'Innings {i+1}')
                    runs = score.get('r', 0)
                    wickets = score.get('w', 0)
                    overs = score.get('o', 0)
                    
                    # Format overs properly
                    overs_display = f"{overs:.1f}" if isinstance(overs, float) else str(overs)
                    
                    display += f"**{inning}**\n"
                    display += f"   {runs}/{wickets} ({overs_display} overs)\n"
                    
                    # Add run rate if available
                    if overs > 0:
                        run_rate = runs / overs if overs > 0 else 0
                        display += f"   Run Rate: {run_rate:.2f}\n"
                    
                    display += f"\n"
            
            # Match status
            status = match.get('status', 'In Progress')
            display += f"📊 **Status:** {status}\n"
            
            # Recent activity (if available)
            recent_balls = match.get('recent_balls', [])
            if recent_balls:
                display += f"\n⚡ **Recent Balls:** {' '.join(recent_balls[-6:])}\n"
            
            display += f"\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
            
            return display
            
        except Exception as e:
            logger.error(f"Error formatting live match: {str(e)}")
            return "Error displaying match information"
    
    def _format_date(self, date_str: str) -> str:
        """Format date string for better display"""
        try:
            # Try to parse and reformat the date
            from datetime import datetime
            
            # Handle different date formats
            for fmt in ['%Y-%m-%dT%H:%M:%S.%fZ', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d']:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    return dt.strftime('%d %b %Y, %I:%M %p')
                except ValueError:
                    continue
            
            # If parsing fails, return original
            return date_str
            
        except Exception:
            return date_str

    def is_current_month_match(self, match_date: str) -> bool:
        """Check if match is in current month or next month"""
        try:
            from datetime import datetime, timedelta
            
            # Parse different date formats
            match_dt = None
            for fmt in ['%Y-%m-%dT%H:%M:%S.%fZ', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%Y-%m-%dT%H:%M:%SZ']:
                try:
                    match_dt = datetime.strptime(match_date, fmt)
                    break
                except ValueError:
                    continue
            
            if not match_dt:
                return True  # Include if we can't parse date
            
            now = datetime.now()
            current_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            next_month_end = (current_month_start + timedelta(days=62)).replace(day=1) - timedelta(days=1)
            
            return current_month_start <= match_dt <= next_month_end
            
        except Exception:
            return True  # Include if error parsing

    def is_international_match(self, match_data: Dict) -> bool:
        """Check if match involves international teams"""
        try:
            teams = match_data.get('teamInfo', [])
            if len(teams) < 2:
                return False
            
            team1_name = teams[0].get('name', '').strip()
            team2_name = teams[1].get('name', '').strip()
            
            # Check if both teams are international
            team1_international = self._is_international_team(team1_name)
            team2_international = self._is_international_team(team2_name)
            
            return team1_international and team2_international
            
        except Exception:
            return False

    def _is_international_team(self, team_name: str) -> bool:
        """Check if team is an international team"""
        if not team_name:
            return False
        
        from config import INTERNATIONAL_TEAMS
        
        # Direct match
        if team_name in INTERNATIONAL_TEAMS:
            return True
        
        # Partial match for team variations
        team_lower = team_name.lower()
        for int_team in INTERNATIONAL_TEAMS:
            if int_team.lower() in team_lower or team_lower in int_team.lower():
                return True
        
        # Check for common international team patterns
        international_patterns = [
            'women', 'men', 'under-19', 'u19', 'a team', 'xi',
            'national', 'country'
        ]
        
        for pattern in international_patterns:
            if pattern in team_lower:
                return True
        
        return False

    def sort_matches_by_priority(self, matches: List[Dict]) -> List[Dict]:
        """Sort matches by priority: International first, then by date"""
        try:
            def match_priority(match):
                # Priority scoring (lower number = higher priority)
                priority = 0
                
                # International matches get highest priority
                if self.is_international_match(match):
                    priority -= 1000
                
                # Current/upcoming matches get priority over past matches
                match_date = match.get('date', '')
                if match_date:
                    try:
                        from datetime import datetime
                        for fmt in ['%Y-%m-%dT%H:%M:%S.%fZ', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d']:
                            try:
                                match_dt = datetime.strptime(match_date, fmt)
                                now = datetime.now()
                                
                                # Future matches get higher priority
                                if match_dt > now:
                                    priority -= 500
                                
                                # Closer matches get higher priority
                                days_diff = abs((match_dt - now).days)
                                priority += days_diff
                                break
                            except ValueError:
                                continue
                    except Exception:
                        pass
                
                # Live matches get highest priority
                status = match.get('status', '').lower()
                if 'live' in status or 'in progress' in status:
                    priority -= 2000
                
                return priority
            
            return sorted(matches, key=match_priority)
            
        except Exception as e:
            logger.error(f"Error sorting matches: {e}")
            return matches
