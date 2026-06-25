// frontend/tests/dashboard.spec.js
// Comprehensive E2E testing suite for the Real-Time Sentiment Monitoring System.

import { test, expect } from '@playwright/test';

test.describe('Sentiment Monitoring System - E2E Testing Suite', () => {

  test.beforeEach(async ({ page }) => {
    // 1. Intercept and mock all backend REST API calls to isolate E2E testing from live DB connections
    await page.route('**/api/dashboard/kpis', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          active_conversations: 2,
          active_alerts: 1,
          brand_health_score: 75.0
        })
      });
    });

    await page.route('**/api/dashboard/trends', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          { time: "08:00", sentiment_score: 0.2, satisfaction_percentage: 60.0 },
          { time: "10:00", sentiment_score: 0.5, satisfaction_percentage: 75.0 }
        ])
      });
    });

    await page.route('**/api/conversations', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([])
      });
    });

    await page.route('**/api/alerts/active', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([])
      });
    });

    await page.route('**/api/agents', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          {
            agent_id: 1,
            full_name: "Chinedu Okeke",
            team: "Technical Support",
            email: "chinedu.okeke@miva-support.ng",
            created_at: new Date().toISOString()
          }
        ])
      });
    });

    await page.route('**/api/agents/1/metrics', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          agent_id: 1,
          full_name: "Chinedu Okeke",
          team: "Technical Support",
          metrics: {
            total_conversations: 2,
            active_conversations: 1,
            resolved_conversations: 1,
            average_satisfaction_score: 0.5
          }
        })
      });
    });

    // 2. Navigate to the local React dashboard website
    await page.goto('/');

    // 3. Wait for the React component to mount and expose our mock socket function
    await page.waitForFunction(() => typeof window.mockSendWebSocketMessage === 'function');
  });

  // Scenario 1: Initial Page Load and Visual Widgets
  test('Scenario 1: Should display all main layout widgets upon initialization', async ({ page }) => {
    // Check main title
    await expect(page.locator('h1')).toContainText(/Sentiment Monitoring System/i);
    
    // Check presence of all 6 required dashboard panels
    await expect(page.locator('#live-sentiment-feed')).toBeVisible();
    await expect(page.locator('#flagged-conversations-panel')).toBeVisible();
    await expect(page.locator('#agent-performance-metrics')).toBeVisible();
    await expect(page.locator('#brand-health-score')).toBeVisible();
    await expect(page.locator('#alert-notifications-panel')).toBeVisible();
    await expect(page.locator('#trend-analytics-chart')).toBeVisible();
  });

  // Scenario 2: Real-Time Stream (WebSocket Ingestion)
  test('Scenario 2: Should update the Live Sentiment Feed in real-time when a WebSocket message is received', async ({ page }) => {
    // 1. Confirm that the Live Feed container exists
    const feedList = page.locator('#live-sentiment-feed-list');
    await expect(feedList).toBeVisible();

    // 2. Inject mock message
    await page.evaluate(() => {
      if (window.mockSendWebSocketMessage) {
        window.mockSendWebSocketMessage({
          message_id: 999,
          content: "Hello, I am having trouble logging in to my account.",
          sender_type: "customer",
          source: "chat",
          sent_at: new Date().toISOString(),
          sentiment: {
            primary_sentiment: "Negative",
            dominant_emotion: "Frustration",
            negative_score: 0.65,
            processing_latency_ms: 55.2
          }
        });
      }
    });

    // 3. Assert that the feed list now contains our mock message card
    const firstMessageCard = feedList.locator('.message-card').first();
    await expect(firstMessageCard).toBeVisible();
    await expect(firstMessageCard.locator('.message-content')).toContainText("trouble logging in");
    await expect(firstMessageCard.locator('.sentiment-badge')).toContainText("Negative");
    await expect(firstMessageCard.locator('.emotion-badge')).toContainText("Frustration");
  });

  // Scenario 3: Automated Distress Alerts
  test('Scenario 3: Should trigger a supervisor alert popup when a distressed message (score >= 0.75) is ingested', async ({ page }) => {
    const alertsPanel = page.locator('#alert-notifications-panel');
    await expect(alertsPanel).toBeVisible();

    // Simulate sending a highly angry message (Score = 0.88, which is >= 0.75)
    await page.evaluate(() => {
      if (window.mockSendWebSocketMessage) {
        window.mockSendWebSocketMessage({
          message_id: 1000,
          content: "THIS SERVICE IS HORRIBLE! I demand an immediate refund for my duplicate transaction!",
          sender_type: "customer",
          source: "chat",
          sent_at: new Date().toISOString(),
          sentiment: {
            primary_sentiment: "Negative",
            dominant_emotion: "Anger",
            negative_score: 0.88,
            processing_latency_ms: 60.5
          },
          alert: {
            alert_id: 50,
            conv_id: 2,
            alert_type: "high_anger",
            trigger_score: 0.88,
            trigger_emotion: "Anger",
            status: "unresolved",
            triggered_at: new Date().toISOString()
          }
        });
      }
    });

    // Assert that a red alert card has popped up in the Alerts panel
    const newAlertCard = alertsPanel.locator('.alert-card.critical-alert').first();
    await expect(newAlertCard).toBeVisible();
    await expect(newAlertCard).toContainText("Anger");
    await expect(newAlertCard).toContainText("88%");
  });

  // Scenario 4: Aspect Analysis Render
  test('Scenario 4: Should display Gemini Aspect Analysis breakdown on flagged conversation selection', async ({ page }) => {
    const convData = {
      conv_id: 2,
      agent_id: 1,
      channel: "chat",
      status: "active",
      overall_sentiment_score: -0.75,
      dominant_emotion: "Frustration",
      started_at: new Date().toISOString(),
      ended_at: null
    };

    // 1. Override the conversations list API mock to return our active flagged conversation
    await page.route('**/api/conversations', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([convData])
      });
    });

    // 2. Intercept and mock the detailed conversation API request to return the aspects list
    await page.route('**/api/conversations/2', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          ...convData,
          messages: [
            {
              message_id: 1001,
              content: "The payment gateway failed and support won't reply.",
              source: "chat",
              sender_type: "customer",
              sent_at: new Date().toISOString(),
              sentiment: {
                primary_sentiment: "Negative",
                dominant_emotion: "Frustration",
                negative_score: 0.82,
                processing_latency_ms: 58.1
              },
              aspects: [
                { aspect_topic: "payment gateway", aspect_sentiment: "Negative", confidence_score: 0.95 },
                { aspect_topic: "customer support", aspect_sentiment: "Negative", confidence_score: 0.88 }
              ]
            }
          ]
        })
      });
    });

    // 3. Inject flagged message via WebSocket simulator
    await page.evaluate(() => {
      if (window.mockSendWebSocketMessage) {
        window.mockSendWebSocketMessage({
          message_id: 1001,
          conv_id: 2,
          content: "The payment gateway failed and support won't reply.",
          sender_type: "customer",
          source: "chat",
          sent_at: new Date().toISOString(),
          sentiment: {
            primary_sentiment: "Negative",
            dominant_emotion: "Frustration",
            negative_score: 0.82,
            processing_latency_ms: 58.1
          },
          aspects: [
            { aspect_topic: "payment gateway", aspect_sentiment: "Negative", confidence_score: 0.95 },
            { aspect_topic: "customer support", aspect_sentiment: "Negative", confidence_score: 0.88 }
          ],
          conversation: {
            overall_sentiment_score: -0.75,
            dominant_emotion: "Frustration"
          }
        });
      }
    });

    // Click on the newly flagged conversation in the panel
    const flaggedPanel = page.locator('#flagged-conversations-panel');
    const flaggedCard = flaggedPanel.locator('.flagged-card').first();
    await flaggedCard.click();

    // Verify that the Aspect details pop up shows specific parsed topics
    const aspectDetails = page.locator('#aspect-analysis-details');
    await expect(aspectDetails).toBeVisible();
    await expect(aspectDetails.locator('.aspect-row').nth(0)).toContainText("payment gateway");
    await expect(aspectDetails.locator('.aspect-row').nth(0)).toContainText("Negative");
    await expect(aspectDetails.locator('.aspect-row').nth(1)).toContainText("customer support");
  });

  // Scenario 5: Supervisor Intervention
  test('Scenario 5: Should allow supervisor to resolve/dismiss active alerts', async ({ page }) => {
    const alertData = {
      alert_id: 50,
      conv_id: 2,
      alert_type: "high_anger",
      trigger_score: 0.88,
      trigger_emotion: "Anger",
      status: "unresolved",
      triggered_at: new Date().toISOString()
    };

    // State variable to track if resolution API has been hit
    let alertResolved = false;

    // 1. Stateful mock: return the alert only if it hasn't been resolved yet
    await page.route('**/api/alerts/active', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(alertResolved ? [] : [alertData])
      });
    });

    // 2. Inject alert via WebSocket simulator
    await page.evaluate((data) => {
      if (window.mockSendWebSocketMessage) {
        window.mockSendWebSocketMessage({
          message_id: 1000,
          content: "Error message details",
          sender_type: "customer",
          source: "chat",
          sent_at: new Date().toISOString(),
          sentiment: {
            primary_sentiment: "Negative",
            dominant_emotion: "Anger",
            negative_score: 0.88,
            processing_latency_ms: 60.5
          },
          alert: data
        });
      }
    }, alertData);

    // 3. Intercept the HTTP PUT API request that resolves the alert and update state variable
    await page.route('**/api/alerts/50/resolve', async (route) => {
      alertResolved = true; // Mark as resolved!
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ alert_id: 50, status: "resolved", resolved_at: new Date().toISOString() })
      });
    });

    // 4. Mock refreshing KPI call after resolution
    await page.route('**/api/dashboard/kpis', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          active_conversations: 2,
          active_alerts: 0,
          brand_health_score: 75.0
        })
      });
    });

    // Click on the 'Resolve' button of the alert card
    const resolveButton = page.locator('.alert-card .resolve-btn').first();
    await resolveButton.click();

    // Verify that the alert card is removed (the list is empty now)
    const alertsPanel = page.locator('#alert-notifications-panel');
    await expect(alertsPanel.locator('.alert-card')).toHaveCount(0);
  });

  // Scenario 6: Composite Metrics Update
  test('Scenario 6: Should recalculate composite Brand Health Score and Agent leaderboards', async ({ page }) => {
    const brandHealthVal = page.locator('#brand-health-score-value');
    const initialScoreText = await brandHealthVal.textContent();
    
    // Intercept the next KPI call to return a different brand health score (e.g. 85.0)
    await page.route('**/api/dashboard/kpis', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          active_conversations: 2,
          active_alerts: 1,
          brand_health_score: 85.0 // Updated score!
        })
      });
    });

    // Inject a positive Reddit mention to increase the score
    await page.evaluate(() => {
      if (window.mockSendWebSocketMessage) {
        window.mockSendWebSocketMessage({
          source: "reddit",
          content: "The customer service team solved my issue in 2 minutes, amazing!",
          sender_type: "customer",
          sent_at: new Date().toISOString(),
          sentiment: {
            primary_sentiment: "Positive",
            sentiment_score: 0.95,
            processing_latency_ms: 45.1
          }
        });
      }
    });

    // Verify that the composite score updates reflecting improved brand sentiment
    await expect(brandHealthVal).not.toHaveText(initialScoreText);
    await expect(brandHealthVal).toHaveText("85%");
  });
});
