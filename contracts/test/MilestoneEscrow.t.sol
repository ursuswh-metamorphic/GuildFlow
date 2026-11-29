// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;
import {SettlementTestBase} from "./SettlementTestBase.sol";
import {MilestoneEscrow} from "../src/MilestoneEscrow.sol";
import {ProtocolCodec} from "../src/ProtocolCodec.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {EvidenceRegistry} from "../src/EvidenceRegistry.sol";
import {AgreementRegistry} from "../src/AgreementRegistry.sol";
import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";

contract WrongDecimalsAsset is ERC20 {
    constructor() ERC20("LOCAL wrong-decimals fixture", "WRONG") {
        require(block.chainid == 31337);
    }
}

contract MilestoneEscrowTest is SettlementTestBase {
    function testConstructorRejectsMissingCodeWrongDecimalsAndRegistryGrafting() public {
        vm.expectRevert(MilestoneEscrow.InvalidConfiguration.selector);
        new MilestoneEscrow(IERC20(outsider), registry, evidence);
        WrongDecimalsAsset wrong = new WrongDecimalsAsset();
        vm.expectRevert(MilestoneEscrow.InvalidConfiguration.selector);
        new MilestoneEscrow(IERC20(address(wrong)), registry, evidence);
        AgreementRegistry other = new AgreementRegistry();
        EvidenceRegistry graft = new EvidenceRegistry(other, address(0));
        vm.expectRevert(MilestoneEscrow.InvalidConfiguration.selector);
        new MilestoneEscrow(IERC20(address(asset)), registry, graft);
    }

    function testSingleAllocatedPayeeAndExactMaximumDurations() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        t.payees = new address[](1);
        t.payees[0] = members[0];
        t.amounts = new uint256[](1);
        t.amounts[0] = 72_000_000;
        t.fallbackPayeeBps = new uint16[](1);
        t.fallbackPayeeBps[0] = 10000;
        t.budget = 72_000_000;
        t.reviewSeconds = 30 days;
        t.challengeSeconds = 30 days;
        t.resolutionSeconds = 90 days;
        fund(t);
        require(
            escrow.getMilestone(project, M1).payees.length == 1
                && tranche(members[1]).state == MilestoneEscrow.State.NONE
        );
        conservation();
    }

    function testFundPinsAllTermsAndFixedRecipients() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        fund(t);
        MilestoneEscrow.Milestone memory m = escrow.getMilestone(project, M1);
        require(m.funded && m.version == 1 && m.client == client && m.resolver == resolver);
        require(m.termsHash == ProtocolCodec.termsLeaf(t) && m.budget == 180_000_000);
        require(m.submissionDeadline == t.submissionDeadline && m.payees.length == 3);
        require(
            escrow.fundedMilestoneCount(project) == 1 && escrow.fundedMilestoneAt(project, 0) == M1
        );
        for (uint256 i; i < 3; ++i) {
            MilestoneEscrow.Tranche memory tr = tranche(members[i]);
            require(
                tr.amount == t.amounts[i] && tr.fallbackPayeeBps == 5000
                    && tr.state == MilestoneEscrow.State.FUNDED
            );
        }
        conservation();
    }

    function testAllAcceptedFixedPayoutsAndDoublePayoutRejection() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        fund(t);
        for (uint256 i; i < 3; ++i) {
            submit(members[i]);
            vm.prank(client);
            escrow.accept(project, M1, members[i]);
        }
        vm.warp(block.timestamp + 60);
        for (uint256 i; i < 3; ++i) {
            vm.prank(outsider);
            escrow.claim(project, M1, members[i]);
            require(asset.balanceOf(members[i]) == t.amounts[i]);
            vm.expectRevert(MilestoneEscrow.InvalidState.selector);
            escrow.claim(project, M1, members[i]);
            vm.expectRevert(MilestoneEscrow.InvalidState.selector);
            escrow.applyTimeout(project, M1, members[i]);
        }
        require(
            asset.balanceOf(outsider) == 0 && escrow.totalOutstanding() == 0
                && escrow.totalPaid() == t.budget
        );
        conservation();
    }

    function testPartialDisputeProtectsOtherContributorsAndResolverAward() public {
        fund(terms(M1, 1));
        for (uint256 i; i < 3; ++i) {
            submit(members[i]);
        }
        vm.prank(client);
        escrow.accept(project, M1, members[0]);
        vm.prank(client);
        escrow.openDispute(project, M1, members[1], keccak256("reason"));
        vm.prank(client);
        escrow.accept(project, M1, members[2]);
        vm.warp(block.timestamp + 60);
        escrow.claim(project, M1, members[0]);
        escrow.claim(project, M1, members[2]);
        require(escrow.totalOutstanding() == 63_000_000 && asset.balanceOf(members[1]) == 0);
        vm.expectRevert(MilestoneEscrow.InvalidState.selector);
        escrow.claim(project, M1, members[1]);
        vm.prank(resolver);
        escrow.resolve(project, M1, members[1], 40_000_000, keccak256("decision"));
        vm.prank(outsider);
        escrow.claim(project, M1, members[1]);
        require(asset.balanceOf(members[1]) == 40_000_000 && asset.balanceOf(client) == 23_000_000);
        require(escrow.totalPaid() == 157_000_000 && escrow.totalRefunded() == 23_000_000);
        conservation();
    }

    function testOnlyClientFundsAndAcceptsOnlyPayeeSubmitsOnlyDisputePartiesAndResolver() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        activate(ProtocolCodec.termsLeaf(t));
        vm.prank(members[0]);
        vm.expectRevert(MilestoneEscrow.Unauthorized.selector);
        escrow.fund(t, new bytes32[](0));
        asset.mint(client, t.budget);
        vm.prank(client);
        asset.approve(address(escrow), t.budget);
        vm.prank(client);
        escrow.fund(t, new bytes32[](0));
        submit(members[0]);
        vm.prank(resolver);
        vm.expectRevert(MilestoneEscrow.Unauthorized.selector);
        escrow.accept(project, M1, members[0]);
        vm.prank(members[1]);
        vm.expectRevert(MilestoneEscrow.Unauthorized.selector);
        escrow.openDispute(project, M1, members[0], ROOT);
        vm.prank(members[0]);
        escrow.openDispute(project, M1, members[0], ROOT);
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.Unauthorized.selector);
        escrow.resolve(project, M1, members[0], 1, ROOT);
        vm.prank(resolver);
        vm.expectRevert(MilestoneEscrow.InvalidState.selector);
        escrow.resolve(project, M1, members[1], 1, ROOT);
        conservation();
    }

    function testSubmissionDeadlineMinusOneEqualPlusOne() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        fund(t);
        vm.warp(t.submissionDeadline - 1);
        vm.expectRevert(MilestoneEscrow.Deadline.selector);
        escrow.applyTimeout(project, M1, members[0]);
        submit(members[0]);
        vm.warp(t.submissionDeadline);
        vm.prank(members[1]);
        evidence.anchor(project, M1, members[1], ROOT);
        vm.prank(members[1]);
        vm.expectRevert(MilestoneEscrow.Deadline.selector);
        escrow.submit(project, M1, ROOT);
        escrow.applyTimeout(project, M1, members[1]);
        vm.warp(block.timestamp + 1);
        escrow.applyTimeout(project, M1, members[2]);
        require(
            asset.balanceOf(client) == 108_000_000
                && tranche(members[1]).state == MilestoneEscrow.State.REFUNDED
        );
        conservation();
    }

    function testReviewAcceptanceBoundaryAndDeterministicLateDeemedAcceptance() public {
        fund(terms(M1, 1));
        for (uint256 i; i < 3; ++i) {
            submit(members[i]);
        }
        uint256 time = block.timestamp;
        vm.warp(time + 119);
        vm.prank(client);
        escrow.accept(project, M1, members[0]);
        vm.warp(time + 120);
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.Deadline.selector);
        escrow.accept(project, M1, members[1]);
        vm.expectRevert(MilestoneEscrow.InvalidState.selector);
        escrow.claim(project, M1, members[1]);
        escrow.applyTimeout(project, M1, members[1]);
        require(tranche(members[1]).acceptedAt == time + 120);
        vm.warp(time + 181);
        escrow.applyTimeout(project, M1, members[2]);
        require(tranche(members[2]).acceptedAt == time + 120);
        escrow.claim(project, M1, members[2]);
        conservation();
    }

    function testAcceptedChallengeMinusOneEqualPlusOneAndNoTimerReset() public {
        fund(terms(M1, 1));
        for (uint256 i; i < 3; ++i) {
            submit(members[i]);
            vm.prank(client);
            escrow.accept(project, M1, members[i]);
        }
        uint256 at = block.timestamp;
        vm.warp(at + 59);
        vm.expectRevert(MilestoneEscrow.Deadline.selector);
        escrow.claim(project, M1, members[0]);
        vm.prank(members[0]);
        escrow.openDispute(project, M1, members[0], ROOT);
        vm.warp(at + 60);
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.Deadline.selector);
        escrow.openDispute(project, M1, members[1], ROOT);
        escrow.claim(project, M1, members[1]);
        vm.warp(at + 61);
        escrow.claim(project, M1, members[2]);
        vm.expectRevert(MilestoneEscrow.InvalidState.selector);
        escrow.applyTimeout(project, M1, members[1]);
        require(tranche(members[1]).acceptedAt == at);
        conservation();
    }

    function testUnmaterializedDeemedAcceptanceHasSameDisputeWindow() public {
        fund(terms(M1, 1));
        for (uint256 i; i < 3; ++i) {
            submit(members[i]);
        }
        uint256 at = block.timestamp;
        vm.warp(at + 179);
        vm.prank(client);
        escrow.openDispute(project, M1, members[0], ROOT);
        escrow.applyTimeout(project, M1, members[1]);
        vm.prank(members[1]);
        escrow.openDispute(project, M1, members[1], ROOT);
        vm.warp(at + 180);
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.Deadline.selector);
        escrow.openDispute(project, M1, members[2], ROOT);
        escrow.applyTimeout(project, M1, members[2]);
        escrow.claim(project, M1, members[2]);
        conservation();
    }

    function testResolverWindowAndFallbackOddRemainder() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        t.amounts[0] = 73;
        t.amounts[1] = 63;
        t.amounts[2] = 45;
        t.budget = 181;
        fund(t);
        for (uint256 i; i < 3; ++i) {
            submit(members[i]);
            vm.prank(client);
            escrow.openDispute(project, M1, members[i], ROOT);
        }
        uint256 at = block.timestamp;
        vm.warp(at + 179);
        vm.expectRevert(MilestoneEscrow.Deadline.selector);
        escrow.applyTimeout(project, M1, members[0]);
        vm.prank(resolver);
        escrow.resolve(project, M1, members[1], 63, ROOT);
        vm.warp(at + 180);
        vm.prank(resolver);
        vm.expectRevert(MilestoneEscrow.Deadline.selector);
        escrow.resolve(project, M1, members[0], 1, ROOT);
        escrow.applyTimeout(project, M1, members[0]);
        escrow.claim(project, M1, members[0]);
        escrow.claim(project, M1, members[1]);
        vm.warp(at + 181);
        escrow.applyTimeout(project, M1, members[2]);
        escrow.claim(project, M1, members[2]);
        require(asset.balanceOf(members[0]) == 36 && asset.balanceOf(client) == 60);
        require(tranche(members[0]).fallbackResolution && tranche(members[0]).decisionHash == 0);
        conservation();
    }

    function testZeroFullBoundedAwardsAndNonzeroReasonDecision() public {
        fund(terms(M1, 1));
        for (uint256 i; i < 3; ++i) {
            submit(members[i]);
        }
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.InvalidHash.selector);
        escrow.openDispute(project, M1, members[0], 0);
        for (uint256 i; i < 3; ++i) {
            vm.prank(client);
            escrow.openDispute(project, M1, members[i], ROOT);
        }
        vm.prank(resolver);
        vm.expectRevert(MilestoneEscrow.InvalidAward.selector);
        escrow.resolve(project, M1, members[0], 72_000_001, ROOT);
        vm.prank(resolver);
        vm.expectRevert(MilestoneEscrow.InvalidHash.selector);
        escrow.resolve(project, M1, members[0], 1, 0);
        vm.prank(resolver);
        escrow.resolve(project, M1, members[0], 0, ROOT);
        escrow.claim(project, M1, members[0]);
        vm.prank(resolver);
        escrow.resolve(project, M1, members[1], 63_000_000, ROOT);
        escrow.claim(project, M1, members[1]);
        require(
            tranche(members[0]).state == MilestoneEscrow.State.REFUNDED
                && asset.balanceOf(client) == 72_000_000
        );
        conservation();
    }

    function testScopedEvidenceWrongMilestonePayeeRootAndNoSubmitReplacement() public {
        fund(terms(M1, 1));
        vm.prank(members[0]);
        evidence.anchor(project, bytes32(uint256(2)), members[0], ROOT);
        vm.prank(members[0]);
        vm.expectRevert(MilestoneEscrow.InvalidEvidence.selector);
        escrow.submit(project, M1, ROOT);
        vm.prank(members[0]);
        evidence.anchor(project, M1, members[0], ROOT);
        vm.prank(members[1]);
        vm.expectRevert(MilestoneEscrow.InvalidEvidence.selector);
        escrow.submit(project, M1, ROOT);
        vm.prank(members[0]);
        vm.expectRevert(MilestoneEscrow.InvalidEvidence.selector);
        escrow.submit(project, M1, keccak256("other"));
        vm.prank(members[0]);
        escrow.submit(project, M1, ROOT);
        conservation();
    }

    function testBadProofOldVersionAndImmutableFundedTermsAcrossVersions() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        fund(t);
        bytes32 oldHash = escrow.getMilestone(project, M1).termsHash;
        ProtocolCodec.Terms memory changed = terms(M1, 2);
        changed.amounts[0] = 1;
        changed.budget = 108_000_001;
        activate(ProtocolCodec.termsLeaf(changed));
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.AlreadyFunded.selector);
        escrow.fund(changed, new bytes32[](0));
        ProtocolCodec.Terms memory old = terms(bytes32(uint256(2)), 1);
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.InvalidTerms.selector);
        escrow.fund(old, new bytes32[](0));
        ProtocolCodec.Terms memory next = terms(bytes32(uint256(2)), 3);
        activate(ProtocolCodec.termsLeaf(next));
        asset.mint(client, next.budget);
        vm.prank(client);
        asset.approve(address(escrow), next.budget);
        ProtocolCodec.Terms memory forged = terms(bytes32(uint256(3)), 3);
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.InvalidProof.selector);
        escrow.fund(forged, new bytes32[](0));
        vm.prank(client);
        escrow.fund(next, new bytes32[](0));
        require(
            escrow.getMilestone(project, M1).termsHash == oldHash
                && escrow.getMilestone(project, M1).version == 1
        );
        require(escrow.totalOutstanding() == 360_000_000);
        conservation();
    }

    function testInvalidTermsAndDurationBoundaries() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        activate(ProtocolCodec.termsLeaf(t));
        t.reviewSeconds = 0;
        _bad(t);
        t.reviewSeconds = 30 days + 1;
        _bad(t);
        t.reviewSeconds = 120;
        t.challengeSeconds = 0;
        _bad(t);
        t.challengeSeconds = 30 days + 1;
        _bad(t);
        t.challengeSeconds = 60;
        t.resolutionSeconds = 0;
        _bad(t);
        t.resolutionSeconds = 90 days + 1;
        _bad(t);
        t.resolutionSeconds = 180;
        t.submissionDeadline = uint64(block.timestamp);
        _bad(t);
        t.submissionDeadline += 1000;
        t.token = outsider;
        _bad(t);
        t.token = address(asset);
        t.budget = 0;
        _bad(t);
        t.budget = 180_000_000;
        t.fallbackPayeeBps[0] = 10001;
        _bad(t);
        t.fallbackPayeeBps[0] = 5000;
        t.amounts[0] = 0;
        _bad(t);
        t.amounts[0] = 72_000_000;
        address first = t.payees[0];
        t.payees[0] = client;
        _bad(t);
        t.payees[0] = first;
        t.payees[1] = t.payees[0];
        _bad(t);
        t.payees[1] = members[1];
        t.amounts = new uint256[](2);
        _bad(t);
    }

    function _bad(ProtocolCodec.Terms memory t) private {
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.InvalidTerms.selector);
        escrow.fund(t, new bytes32[](0));
    }

    function testFalseAndFeeIncomingTransfersRollbackFunding() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        activate(ProtocolCodec.termsLeaf(t));
        asset.mint(client, t.budget);
        vm.prank(client);
        asset.approve(address(escrow), t.budget);
        asset.attack(1, address(0), "");
        vm.prank(client);
        vm.expectRevert();
        escrow.fund(t, new bytes32[](0));
        asset.attack(2, address(0), "");
        vm.prank(client);
        vm.expectRevert(MilestoneEscrow.InexactTransfer.selector);
        escrow.fund(t, new bytes32[](0));
        require(
            !escrow.getMilestone(project, M1).funded && escrow.totalFunded() == 0
                && escrow.fundedMilestoneCount(project) == 0
        );
        require(asset.balanceOf(client) == t.budget && asset.balanceOf(address(escrow)) == 0);
    }

    function testSecondTransferFailureRollsBackFirstTransferAndAllCounters() public {
        fund(terms(M1, 1));
        submit(members[0]);
        vm.prank(client);
        escrow.openDispute(project, M1, members[0], ROOT);
        vm.prank(resolver);
        escrow.resolve(project, M1, members[0], 40_000_000, ROOT);
        asset.feeOn(client);
        asset.attack(2, address(0), "");
        vm.expectRevert(MilestoneEscrow.InexactTransfer.selector);
        escrow.claim(project, M1, members[0]);
        require(
            tranche(members[0]).state == MilestoneEscrow.State.RESOLVED
                && tranche(members[0]).paid == 0
        );
        require(
            asset.balanceOf(members[0]) == 0 && asset.balanceOf(client) == 0
                && escrow.totalPaid() == 0
        );
        conservation();
        asset.attack(0, address(0), "");
        escrow.claim(project, M1, members[0]);
        conservation();
    }

    function testReentrantTokenCannotChangeTrancheOrFunding() public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        activate(ProtocolCodec.termsLeaf(t));
        asset.mint(client, t.budget);
        vm.prank(client);
        asset.approve(address(escrow), t.budget);
        asset.attack(3, address(escrow), abi.encodeCall(escrow.fund, (t, new bytes32[](0))));
        vm.prank(client);
        escrow.fund(t, new bytes32[](0));
        require(!asset.reentrySucceeded());
        submit(members[0]);
        vm.prank(client);
        escrow.accept(project, M1, members[0]);
        vm.warp(block.timestamp + 60);
        asset.attack(3, address(escrow), abi.encodeCall(escrow.claim, (project, M1, members[0])));
        escrow.claim(project, M1, members[0]);
        require(!asset.reentrySucceeded() && asset.balanceOf(members[0]) == 72_000_000);
        conservation();
    }

    function testUnsolicitedTokensNeverAllocateOrRedirect() public {
        fund(terms(M1, 1));
        asset.mint(address(escrow), 123);
        vm.warp(block.timestamp + 1000);
        for (uint256 i; i < 3; ++i) {
            escrow.applyTimeout(project, M1, members[i]);
        }
        require(
            asset.balanceOf(address(escrow)) == 123 && escrow.totalOutstanding() == 0
                && escrow.totalRefunded() == 180_000_000
        );
        vm.expectRevert(MilestoneEscrow.InvalidState.selector);
        escrow.claim(project, M1, outsider);
        conservation();
    }

    function testFuzzBoundedAwardConservesEveryUnit(uint128 raw, uint16 bps) public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        uint256 amount = uint256(raw) + 1;
        t.amounts[0] = amount;
        t.budget = amount + t.amounts[1] + t.amounts[2];
        t.fallbackPayeeBps[0] = bps % 10001;
        fund(t);
        submit(members[0]);
        vm.prank(client);
        escrow.openDispute(project, M1, members[0], ROOT);
        uint256 award = amount * uint256(bps % 10001) / 10000;
        vm.prank(resolver);
        escrow.resolve(project, M1, members[0], award, ROOT);
        escrow.claim(project, M1, members[0]);
        require(asset.balanceOf(members[0]) + asset.balanceOf(client) == amount);
        conservation();
    }

    function testFuzzFallbackAvoidsMultiplicationOverflow(uint256 raw, uint16 bps) public {
        ProtocolCodec.Terms memory t = terms(M1, 1);
        uint256 amount = raw % (type(uint256).max - 108_000_001) + 1;
        t.amounts[0] = amount;
        t.budget = amount + t.amounts[1] + t.amounts[2];
        t.fallbackPayeeBps[0] = bps % 10001;
        fund(t);
        submit(members[0]);
        vm.prank(client);
        escrow.openDispute(project, M1, members[0], ROOT);
        vm.warp(block.timestamp + 180);
        escrow.applyTimeout(project, M1, members[0]);
        escrow.claim(project, M1, members[0]);
        uint256 whole = (amount / 10000) * (bps % 10001);
        uint256 remainder = (amount % 10000) * (bps % 10001) / 10000;
        uint256 expected = whole + remainder;
        require(asset.balanceOf(members[0]) == expected, "FALLBACK_ROUNDING");
        require(asset.balanceOf(members[0]) + asset.balanceOf(client) == amount);
        conservation();
    }
}
