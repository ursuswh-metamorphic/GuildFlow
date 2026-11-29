// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {IERC20Metadata} from "@openzeppelin/contracts/token/ERC20/extensions/IERC20Metadata.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import {MerkleProof} from "@openzeppelin/contracts/utils/cryptography/MerkleProof.sol";
import {Math} from "@openzeppelin/contracts/utils/math/Math.sol";
import {AgreementRegistry} from "./AgreementRegistry.sol";
import {EvidenceRegistry} from "./EvidenceRegistry.sol";
import {ProtocolCodec} from "./ProtocolCodec.sol";

/// @notice Immutable per-contributor obligations. No owner, upgrade, cancellation or sweep.
contract MilestoneEscrow is ReentrancyGuard {
    using SafeERC20 for IERC20;
    IERC20 public immutable token;
    AgreementRegistry public immutable agreementRegistry;
    EvidenceRegistry public immutable evidenceRegistry;
    uint256 public totalFunded;
    uint256 public totalOutstanding;
    uint256 public totalPaid;
    uint256 public totalRefunded;

    enum State {
        NONE,
        FUNDED,
        SUBMITTED,
        ACCEPTED,
        DISPUTED,
        RESOLVED,
        SETTLED,
        REFUNDED
    }

    struct Milestone {
        bool funded;
        uint256 version;
        bytes32 termsHash;
        uint256 budget;
        uint64 submissionDeadline;
        uint32 reviewSeconds;
        uint32 challengeSeconds;
        uint32 resolutionSeconds;
        address client;
        address resolver;
        address[] payees;
        uint256 outstanding;
        uint256 paid;
        uint256 refunded;
    }

    struct Tranche {
        uint256 amount;
        uint16 fallbackPayeeBps;
        State state;
        bytes32 submissionRoot;
        uint256 submittedAt;
        uint256 acceptedAt;
        uint256 disputedAt;
        uint256 awardPayee;
        bytes32 reasonHash;
        bytes32 decisionHash;
        bool fallbackResolution;
        uint256 paid;
        uint256 refunded;
    }
    mapping(bytes32 => mapping(bytes32 => Milestone)) private milestones;
    mapping(bytes32 => mapping(bytes32 => mapping(address => Tranche))) private tranches;
    mapping(bytes32 => bytes32[]) private fundedIds;

    error InvalidConfiguration();
    error InvalidTerms();
    error InvalidProof();
    error AlreadyFunded();
    error Unauthorized();
    error InvalidState();
    error Deadline();
    error InvalidEvidence();
    error InvalidHash();
    error InvalidAward();
    error InexactTransfer();

    event MilestoneFunded(
        bytes32 indexed projectId,
        bytes32 indexed milestoneId,
        address indexed client,
        uint256 version,
        bytes32 termsHash,
        uint256 budget
    );
    event TrancheAllocated(
        bytes32 indexed projectId,
        bytes32 indexed milestoneId,
        address indexed payee,
        uint256 amount,
        uint16 fallbackPayeeBps
    );
    event EvidenceSubmitted(
        bytes32 indexed projectId,
        bytes32 indexed milestoneId,
        address indexed payee,
        bytes32 root,
        uint256 submittedAt
    );
    event TrancheAccepted(
        bytes32 indexed projectId,
        bytes32 indexed milestoneId,
        address indexed payee,
        uint256 acceptedAt,
        bool deemed
    );
    event DisputeOpened(
        bytes32 indexed projectId,
        bytes32 indexed milestoneId,
        address indexed payee,
        address opener,
        bytes32 reasonHash,
        uint256 disputedAt
    );
    event DisputeResolved(
        bytes32 indexed projectId,
        bytes32 indexed milestoneId,
        address indexed payee,
        uint256 awardPayee,
        bool fallbackResolution,
        bytes32 decisionHash
    );
    event TrancheSettled(
        bytes32 indexed projectId,
        bytes32 indexed milestoneId,
        address indexed payee,
        uint256 payeeUnits,
        uint256 refundUnits
    );
    event TrancheRefunded(
        bytes32 indexed projectId,
        bytes32 indexed milestoneId,
        address indexed payee,
        uint256 refundUnits
    );

    constructor(IERC20 asset, AgreementRegistry registry, EvidenceRegistry evidence) {
        if (
            address(asset).code.length == 0 || address(registry).code.length == 0
                || address(evidence).code.length == 0
                || IERC20Metadata(address(asset)).decimals() != 6
                || address(evidence.agreementRegistry()) != address(registry)
        ) revert InvalidConfiguration();
        token = asset;
        agreementRegistry = registry;
        evidenceRegistry = evidence;
    }

    function termsHash(ProtocolCodec.Terms calldata t) public pure returns (bytes32) {
        return ProtocolCodec.termsLeaf(t);
    }

    function fund(ProtocolCodec.Terms calldata t, bytes32[] calldata proof) external nonReentrant {
        (address client, address resolver, bytes32 leaf) = _validate(t, proof);
        _recordFunding(t, client, resolver, leaf);
        uint256 beforeBalance = token.balanceOf(address(this));
        token.safeTransferFrom(client, address(this), t.budget);
        uint256 afterBalance = token.balanceOf(address(this));
        if (afterBalance < beforeBalance || afterBalance - beforeBalance != t.budget) {
            revert InexactTransfer();
        }
        emit MilestoneFunded(t.projectId, t.milestoneId, client, t.version, leaf, t.budget);
        for (uint256 i; i < t.payees.length; ++i) {
            emit TrancheAllocated(
                t.projectId, t.milestoneId, t.payees[i], t.amounts[i], t.fallbackPayeeBps[i]
            );
        }
    }

    function _validate(ProtocolCodec.Terms calldata t, bytes32[] calldata proof)
        private
        view
        returns (address client, address resolver, bytes32 leaf)
    {
        if (milestones[t.projectId][t.milestoneId].funded) revert AlreadyFunded();
        if (
            t.version == 0 || agreementRegistry.activeVersion(t.projectId) != t.version
                || t.token != address(token) || t.milestoneId == 0 || t.budget == 0
                || t.submissionDeadline <= block.timestamp || t.reviewSeconds == 0
                || t.reviewSeconds > 30 days || t.challengeSeconds == 0
                || t.challengeSeconds > 30 days || t.resolutionSeconds == 0
                || t.resolutionSeconds > 90 days || t.payees.length == 0 || t.payees.length > 5
                || t.payees.length != t.amounts.length
                || t.payees.length != t.fallbackPayeeBps.length
        ) {
            revert InvalidTerms();
        }
        (client,, resolver) = agreementRegistry.getParties(t.projectId);
        if (msg.sender != client) revert Unauthorized();
        address prior;
        uint256 sum;
        for (uint256 i; i < t.payees.length; ++i) {
            if (
                t.payees[i] <= prior || !agreementRegistry.isContributor(t.projectId, t.payees[i])
                    || t.amounts[i] == 0 || t.fallbackPayeeBps[i] > 10000
            ) revert InvalidTerms();
            prior = t.payees[i];
            sum += t.amounts[i];
        }
        if (sum != t.budget) revert InvalidTerms();
        leaf = termsHash(t);
        (, bytes32 root) = agreementRegistry.getVersion(t.projectId, t.version);
        if (!MerkleProof.verifyCalldata(proof, root, leaf)) revert InvalidProof();
    }

    function _recordFunding(
        ProtocolCodec.Terms calldata t,
        address client,
        address resolver,
        bytes32 leaf
    ) private {
        Milestone storage m = milestones[t.projectId][t.milestoneId];
        m.funded = true;
        m.version = t.version;
        m.termsHash = leaf;
        m.budget = t.budget;
        m.submissionDeadline = t.submissionDeadline;
        m.reviewSeconds = t.reviewSeconds;
        m.challengeSeconds = t.challengeSeconds;
        m.resolutionSeconds = t.resolutionSeconds;
        m.client = client;
        m.resolver = resolver;
        m.payees = t.payees;
        m.outstanding = t.budget;
        fundedIds[t.projectId].push(t.milestoneId);
        totalFunded += t.budget;
        totalOutstanding += t.budget;
        for (uint256 i; i < t.payees.length; ++i) {
            Tranche storage tranche = tranches[t.projectId][t.milestoneId][t.payees[i]];
            tranche.amount = t.amounts[i];
            tranche.fallbackPayeeBps = t.fallbackPayeeBps[i];
            tranche.state = State.FUNDED;
        }
    }

    function submit(bytes32 projectId, bytes32 milestoneId, bytes32 root) external nonReentrant {
        (Milestone storage m, Tranche storage t) = _tranche(projectId, milestoneId, msg.sender);
        if (t.state != State.FUNDED) revert InvalidState();
        if (block.timestamp >= m.submissionDeadline) revert Deadline();
        if (root == 0 || !evidenceRegistry.isAnchored(projectId, milestoneId, msg.sender, root)) {
            revert InvalidEvidence();
        }
        t.state = State.SUBMITTED;
        t.submissionRoot = root;
        t.submittedAt = block.timestamp;
        emit EvidenceSubmitted(projectId, milestoneId, msg.sender, root, block.timestamp);
    }

    function accept(bytes32 projectId, bytes32 milestoneId, address payee) external nonReentrant {
        (Milestone storage m, Tranche storage t) = _tranche(projectId, milestoneId, payee);
        if (msg.sender != m.client) revert Unauthorized();
        if (t.state != State.SUBMITTED) revert InvalidState();
        if (block.timestamp >= t.submittedAt + m.reviewSeconds) revert Deadline();
        t.state = State.ACCEPTED;
        t.acceptedAt = block.timestamp;
        emit TrancheAccepted(projectId, milestoneId, payee, block.timestamp, false);
    }

    function openDispute(bytes32 projectId, bytes32 milestoneId, address payee, bytes32 reasonHash)
        external
        nonReentrant
    {
        (Milestone storage m, Tranche storage t) = _tranche(projectId, milestoneId, payee);
        if (msg.sender != m.client && msg.sender != payee) revert Unauthorized();
        if (reasonHash == 0) revert InvalidHash();
        uint256 end;
        if (t.state == State.SUBMITTED) end = t.submittedAt + m.reviewSeconds + m.challengeSeconds;
        else if (t.state == State.ACCEPTED) end = t.acceptedAt + m.challengeSeconds;
        else revert InvalidState();
        if (block.timestamp >= end) revert Deadline();
        t.state = State.DISPUTED;
        t.disputedAt = block.timestamp;
        t.reasonHash = reasonHash;
        emit DisputeOpened(projectId, milestoneId, payee, msg.sender, reasonHash, block.timestamp);
    }

    function resolve(
        bytes32 projectId,
        bytes32 milestoneId,
        address payee,
        uint256 awardPayee,
        bytes32 decisionHash
    ) external nonReentrant {
        (Milestone storage m, Tranche storage t) = _tranche(projectId, milestoneId, payee);
        if (msg.sender != m.resolver) revert Unauthorized();
        if (t.state != State.DISPUTED) revert InvalidState();
        if (block.timestamp >= t.disputedAt + m.resolutionSeconds) revert Deadline();
        if (awardPayee > t.amount) revert InvalidAward();
        if (decisionHash == 0) revert InvalidHash();
        t.state = State.RESOLVED;
        t.awardPayee = awardPayee;
        t.decisionHash = decisionHash;
        emit DisputeResolved(projectId, milestoneId, payee, awardPayee, false, decisionHash);
    }

    function claim(bytes32 projectId, bytes32 milestoneId, address payee) external nonReentrant {
        (Milestone storage m, Tranche storage t) = _tranche(projectId, milestoneId, payee);
        uint256 award;
        if (t.state == State.ACCEPTED) {
            if (block.timestamp < t.acceptedAt + m.challengeSeconds) revert Deadline();
            award = t.amount;
        } else if (t.state == State.RESOLVED) {
            award = t.awardPayee;
        } else {
            revert InvalidState();
        }
        _settle(projectId, milestoneId, payee, m, t, award);
    }

    function applyTimeout(bytes32 projectId, bytes32 milestoneId, address payee)
        external
        nonReentrant
    {
        (Milestone storage m, Tranche storage t) = _tranche(projectId, milestoneId, payee);
        if (t.state == State.FUNDED) {
            if (block.timestamp < m.submissionDeadline) revert Deadline();
            _settle(projectId, milestoneId, payee, m, t, 0);
        } else if (t.state == State.SUBMITTED) {
            uint256 end = t.submittedAt + m.reviewSeconds;
            if (block.timestamp < end) revert Deadline();
            t.state = State.ACCEPTED;
            t.acceptedAt = end;
            emit TrancheAccepted(projectId, milestoneId, payee, end, true);
        } else if (t.state == State.DISPUTED) {
            if (block.timestamp < t.disputedAt + m.resolutionSeconds) revert Deadline();
            t.state = State.RESOLVED;
            t.awardPayee = Math.mulDiv(t.amount, t.fallbackPayeeBps, 10000);
            t.fallbackResolution = true; // No resolver-authored decision document exists.
            emit DisputeResolved(projectId, milestoneId, payee, t.awardPayee, true, bytes32(0));
        } else {
            revert InvalidState();
        }
    }

    function _settle(
        bytes32 projectId,
        bytes32 milestoneId,
        address payee,
        Milestone storage m,
        Tranche storage t,
        uint256 award
    ) private {
        uint256 refund = t.amount - award;
        t.state = award == 0 ? State.REFUNDED : State.SETTLED;
        t.awardPayee = award;
        t.paid = award;
        t.refunded = refund;
        m.outstanding -= t.amount;
        m.paid += award;
        m.refunded += refund;
        totalOutstanding -= t.amount;
        totalPaid += award;
        totalRefunded += refund;
        _transferExact(payee, award);
        _transferExact(m.client, refund);
        emit TrancheSettled(projectId, milestoneId, payee, award, refund);
        if (award == 0) emit TrancheRefunded(projectId, milestoneId, payee, refund);
    }

    function _transferExact(address recipient, uint256 amount) private {
        if (amount == 0) return;
        uint256 held = token.balanceOf(address(this));
        uint256 received = token.balanceOf(recipient);
        token.safeTransfer(recipient, amount);
        uint256 afterHeld = token.balanceOf(address(this));
        uint256 afterReceived = token.balanceOf(recipient);
        if (
            afterHeld > held || held - afterHeld != amount || afterReceived < received
                || afterReceived - received != amount
        ) revert InexactTransfer();
    }

    function _tranche(bytes32 projectId, bytes32 milestoneId, address payee)
        private
        view
        returns (Milestone storage m, Tranche storage t)
    {
        m = milestones[projectId][milestoneId];
        t = tranches[projectId][milestoneId][payee];
        if (!m.funded || t.amount == 0) revert InvalidState();
    }

    function getMilestone(bytes32 projectId, bytes32 milestoneId)
        external
        view
        returns (Milestone memory)
    {
        return milestones[projectId][milestoneId];
    }

    function getTranche(bytes32 projectId, bytes32 milestoneId, address payee)
        external
        view
        returns (Tranche memory)
    {
        return tranches[projectId][milestoneId][payee];
    }

    function fundedMilestoneCount(bytes32 projectId) external view returns (uint256) {
        return fundedIds[projectId].length;
    }

    function fundedMilestoneAt(bytes32 projectId, uint256 index) external view returns (bytes32) {
        return fundedIds[projectId][index];
    }
}
